"""Cross-subject sleep staging on Sleep-EDF Expanded (PhysioNet, sleep-cassette), with honest evaluation.

Question: how much does accuracy drop when the model has never seen the person, compared with a
random split of epochs (which lets the same person's data sit in both train and test)?

Run on real data  : python sleep_staging.py --subjects 20          (downloads ~ 20 subjects via MNE; needs physionet.org)
Smoke test (fake) : python sleep_staging.py --synthetic            (random data only to check the code path; results are NOT science)
"""
import argparse, json, platform, sys, datetime, hashlib
from pathlib import Path
import numpy as np, pandas as pd
from scipy.signal import welch
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold, KFold
from sklearn.metrics import f1_score, cohen_kappa_score, accuracy_score

HERE = Path(__file__).resolve().parent
BANDS = dict(delta=(0.5, 4), theta=(4, 8), alpha=(8, 12), sigma=(12, 16), beta=(16, 30))
STAGES = ["W", "N1", "N2", "N3", "REM"]
FS = 100.0; EPOCH_S = 30

def band_features(epoch, fs=FS):
    """epoch: (n_channels, n_samples) -> log10 band power per channel + relative power + log total power."""
    f, p = welch(epoch, fs=fs, nperseg=int(4 * fs), axis=-1)
    tot = p[:, (f >= 0.5) & (f < 30)].sum(-1)
    feats = []
    for lo, hi in BANDS.values():
        bp = p[:, (f >= lo) & (f < hi)].sum(-1)
        feats += [np.log10(bp + 1e-20), bp / (tot + 1e-20)]
    feats.append(np.log10(tot + 1e-20))
    return np.concatenate(feats)

def load_real(n_subjects):
    import mne
    from mne.datasets.sleep_physionet.age import fetch_data
    mne.set_log_level("WARNING")
    files = fetch_data(subjects=list(range(n_subjects)), recording=[1])
    ann_map = {"Sleep stage W": 0, "Sleep stage 1": 1, "Sleep stage 2": 2, "Sleep stage 3": 3, "Sleep stage 4": 3, "Sleep stage R": 4}
    X, y, g, meta = [], [], [], []
    for subj, (psg, hyp) in enumerate(files):
        raw = mne.io.read_raw_edf(psg, stim_channel="marker", misc=["rectal"], preload=True)
        raw.pick(["EEG Fpz-Cz", "EEG Pz-Oz"]).resample(FS)
        ann = mne.read_annotations(hyp); ann.crop(ann[1]["onset"] - 30 * 60, ann[-2]["onset"] + 30 * 60)   # drop long wake at start/end
        raw.set_annotations(ann)
        ev, _ = mne.events_from_annotations(raw, event_id=ann_map, chunk_duration=EPOCH_S)
        ep = mne.Epochs(raw, ev, tmin=0, tmax=EPOCH_S - 1 / FS, baseline=None, preload=True)
        data = ep.get_data(); lab = ep.events[:, 2]
        for d, l in zip(data, lab):
            X.append(band_features(d)); y.append(l); g.append(subj)
        meta.append(dict(subject=subj, psg=Path(psg).name, epochs=len(lab)))
    return np.array(X), np.array(y), np.array(g), pd.DataFrame(meta)

def load_synthetic(n_subjects=10, per=300, seed=0):
    """Fake data with a person-specific offset, so the participant-wise vs random-split gap code path is exercised."""
    r = np.random.default_rng(seed); X, y, g = [], [], []
    stage_mean = r.normal(0, 1, (5, 22))
    for s in range(n_subjects):
        off = r.normal(0, 1.2, 22)
        for _ in range(per):
            k = r.integers(0, 5); X.append(stage_mean[k] * 0.6 + off + r.normal(0, 1, 22)); y.append(k); g.append(s)
    return np.array(X), np.array(y), np.array(g), pd.DataFrame(dict(subject=range(n_subjects), epochs=per))

def models(seed=0):
    return {"logreg": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")),
            "random_forest": RandomForestClassifier(n_estimators=200, max_depth=12, class_weight="balanced", n_jobs=2, random_state=seed)}

def evaluate(X, y, g, n_splits=5, seed=0):
    rng = np.random.default_rng(seed); rows, per_subject = [], []
    for name in models():
        for scheme in ("participant_wise", "random_epochs", "participant_wise_shuffled_labels"):
            pred = np.zeros_like(y)
            yy = y.copy()
            if scheme == "participant_wise_shuffled_labels":              # canary: labels permuted inside each person, so no signal remains
                for s in np.unique(g): idx = np.where(g == s)[0]; yy[idx] = rng.permutation(y[idx])
            splitter = (KFold(n_splits, shuffle=True, random_state=seed).split(X) if scheme == "random_epochs"
                        else GroupKFold(n_splits).split(X, groups=g))
            for tr, te in splitter:
                m = models(seed)[name]; m.fit(X[tr], yy[tr]); pred[te] = m.predict(X[te])
            rows.append(dict(model=name, scheme=scheme, accuracy=accuracy_score(yy, pred), macro_f1=f1_score(yy, pred, average="macro"),
                             kappa=cohen_kappa_score(yy, pred)))
            if scheme == "participant_wise":
                for s in np.unique(g):
                    i = g == s; per_subject.append(dict(model=name, subject=int(s), macro_f1=f1_score(y[i], pred[i], average="macro"), kappa=cohen_kappa_score(y[i], pred[i])))
    return pd.DataFrame(rows), pd.DataFrame(per_subject)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--subjects", type=int, default=20); ap.add_argument("--synthetic", action="store_true")
    a = ap.parse_args()
    tag = "SYNTHETIC_SMOKE_TEST" if a.synthetic else f"sleep_edf_{a.subjects}_subjects"
    X, y, g, meta = load_synthetic() if a.synthetic else load_real(a.subjects)
    res, per = evaluate(X, y, g)
    out = HERE / "results" / tag; out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "summary.csv", index=False); per.to_csv(out / "per_subject.csv", index=False); meta.to_csv(out / "recordings.csv", index=False)
    json.dump(dict(script="sleep_staging.py", mode=tag, n_epochs=int(len(y)), n_subjects=int(len(np.unique(g))),
                   stage_counts={STAGES[k]: int((y == k).sum()) for k in np.unique(y)}, python=sys.version.split()[0], platform=platform.platform(),
                   utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")), open(out / "run_info.json", "w"), indent=2)
    print(res.round(3).to_string(index=False))
