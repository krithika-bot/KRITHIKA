"""Time course of motor-imagery desynchronisation, and how early a cross-subject decoder can decide.

Hypotheses, written BEFORE the first run (they may be refuted):
  H1  At group level, mu desynchronisation (ERD) over the hemisphere contralateral to the imagined hand is stronger than
      over the ipsilateral hemisphere, and the difference is present within the first 1-2 s after the cue.
  H2  Cross-subject decoding accuracy (CSP + shrinkage LDA, participant-wise folds) rises with the amount of post-cue EEG
      and is above chance with 1 s of data; the gain flattens after about 2-3 s.
  Controls: (a) training labels shuffled within participant must give about 50%; (b) the PRE-cue window (-1 to 0 s, before the
  class is known) must give about 50%. A result well above 50% in (b) would mean the pipeline leaks label information.
  Added after seeing a first partial run: non-overlapping post-cue bins, to see WHEN the decodable information appears
  (the first partial run reached its best accuracy in the first 0.5 s, which H2 did not predict).

Input : raw EEGMMIDB EDFs for the 104 participants of the decoding study (runs 4, 8, 12), --raw-root.
Output: results/*.csv, results/summary.md, results/run_info.json, figures/*.png
"""
import argparse, datetime, json, platform
from pathlib import Path
import numpy as np, pandas as pd
import mne
from mne.datasets import eegbci
from mne.decoding import CSP
from scipy import signal
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
mne.set_log_level("ERROR")

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "eeg-gnn-fyp" / "results" / "full_cohort"
ap = argparse.ArgumentParser(); ap.add_argument("--raw-root", required=True); RAW = Path(ap.parse_args().raw_root)
RUNS = (4, 8, 12); WINS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0]; NBOOT = 2000
rng = np.random.default_rng(0)
subs = sorted(pd.read_csv(SRC / "deep" / "preds.csv").subject.unique())

erd_curves = {}      # subject -> dict(contra, ipsi) arrays over time bins
Xd, yd, gd = [], [], []
TB = np.arange(-1.0, 4.0 + 1e-9, 0.25)                  # time bins for the ERD curve
for s in subs:
    eps_mu, eps_dec = [], []
    for r in RUNS:
        raw = mne.io.read_raw_edf(RAW / f"S{s:03d}" / f"S{s:03d}R{r:02d}.edf", preload=True); eegbci.standardize(raw)
        ev, _ = mne.events_from_annotations(raw, event_id=dict(T1=2, T2=3))
        mu = raw.copy().filter(8, 13, fir_design="firwin", picks=["C3", "C4"]); mu.pick(["C3", "C4"])
        mu.apply_hilbert(envelope=True)
        eps_mu.append(mne.Epochs(mu, ev, dict(left=2, right=3), tmin=-1.0, tmax=4.0, baseline=None, preload=True))
        dec = raw.copy().filter(8, 30, fir_design="firwin"); dec.pick("eeg")
        eps_dec.append(mne.Epochs(dec, ev, dict(left=2, right=3), tmin=-1.0, tmax=3.99375, baseline=None, preload=True))
    em = mne.concatenate_epochs(eps_mu); ed = mne.concatenate_epochs(eps_dec)
    y = (em.events[:, 2] == 3).astype(int); P = em.get_data() ** 2        # power envelope (trials, [C3,C4], time)
    t = em.times; base = P[..., (t >= -1.0) & (t < 0.0)].mean(-1, keepdims=True)
    erd = 100 * (P - base) / base                                           # percent change from baseline
    c3, c4 = em.ch_names.index("C3"), em.ch_names.index("C4")
    contra = np.where((y == 0)[:, None], erd[:, c4], erd[:, c3]); ipsi = np.where((y == 0)[:, None], erd[:, c3], erd[:, c4])
    binned = lambda a: np.array([np.median(a[:, (t >= lo) & (t < lo + 0.25)].mean(-1)) for lo in TB[:-1]])   # median over trials per bin
    erd_curves[s] = dict(contra=binned(contra), ipsi=binned(ipsi))
    ydec = (ed.events[:, 2] == 3).astype(int)                                  # decoding labels come from the decoding epochs themselves
    Xd.append(ed.get_data()[..., ::2].astype(np.float32)); yd.append(ydec); gd.append(np.full(len(ydec), s))
    n_erd = len(y); n_dec = len(ydec)
    if n_erd != n_dec: print('  note: subject', s, 'ERD epochs', n_erd, 'decoding epochs', n_dec, flush=True)
    print("loaded", s, flush=True)
X = np.concatenate(Xd); y = np.concatenate(yd); g = np.concatenate(gd); del Xd

# ---- H1: group-level ERD curves
tc = TB[:-1] + 0.125
C = np.stack([erd_curves[s]["contra"] for s in subs]); I = np.stack([erd_curves[s]["ipsi"] for s in subs])
def boot_ci(a):
    idx = rng.integers(0, a.shape[0], (NBOOT, a.shape[0])); b = np.median(a[idx], axis=1)
    return np.percentile(b, [2.5, 97.5], axis=0)
ci_c, ci_i, ci_d = boot_ci(C), boot_ci(I), boot_ci(C - I)
curve = pd.DataFrame(dict(time_s=tc, contra_median=np.median(C, 0), contra_lo=ci_c[0], contra_hi=ci_c[1],
                          ipsi_median=np.median(I, 0), ipsi_lo=ci_i[0], ipsi_hi=ci_i[1],
                          diff_median=np.median(C - I, 0), diff_lo=ci_d[0], diff_hi=ci_d[1]))
curve.to_csv(HERE / "results" / "erd_time_course.csv", index=False)

# ---- H2: cross-subject decoding (participant-wise 5-fold; GroupKFold is deterministic). Data are at 80 Hz, epoch starts at -1 s.
sf = 80.0; folds = list(GroupKFold(5).split(X, y, g)); rows = []; per_subj = {}
def seg(a, b): return slice(int(round((a + 1.0) * sf)), int(round((b + 1.0) * sf)))
SPECS = [("cumulative", 0.0, w) for w in WINS] + [("bin", a, b) for a, b in [(0.0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 3.0), (3.0, 3.99)]] + [("pre-cue control", -1.0, 0.0)]
for kind, a, b in SPECS:
    sl = seg(a, b); pred = np.zeros(len(y), int); shuffle = kind == "cumulative" and b in (1.0, 4.0); pred_sh = np.zeros(len(y), int)
    for tr, te in folds:
        clf = make_pipeline(CSP(n_components=6, log=True, reg="ledoit_wolf"), LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"))
        clf.fit(np.ascontiguousarray(X[tr][:, :, sl]), y[tr]); pred[te] = clf.predict(np.ascontiguousarray(X[te][:, :, sl]))
        if shuffle:
            ysh = y[tr].copy()
            for sub in np.unique(g[tr]): m = g[tr] == sub; ysh[m] = rng.permutation(ysh[m])
            clf.fit(np.ascontiguousarray(X[tr][:, :, sl]), ysh); pred_sh[te] = clf.predict(np.ascontiguousarray(X[te][:, :, sl]))
    acc = pd.Series((pred == y).astype(float)).groupby(g).mean()
    idx = rng.integers(0, len(acc), (NBOOT, len(acc))); bb = acc.values[idx].mean(1)
    row = dict(kind=kind, start_s=a, end_s=b, mean_participant_accuracy=acc.mean(), ci_lo=np.percentile(bb, 2.5), ci_hi=np.percentile(bb, 97.5),
               frac_participants_above_chance=float((acc > 0.5).mean()))
    if shuffle: row["label_shuffle_control"] = pd.Series((pred_sh == y).astype(float)).groupby(g).mean().mean()
    rows.append(row); per_subj[f"{kind}_{a}_{b}"] = acc; print(kind, a, b, round(acc.mean(), 3), flush=True)
dec = pd.DataFrame(rows); dec.to_csv(HERE / "results" / "decoding_vs_window.csv", index=False)
pd.DataFrame(per_subj).to_csv(HERE / "results" / "per_participant_accuracy_by_window.csv")
cum = dec[dec.kind == "cumulative"]

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(tc, curve.contra_median, label="contralateral"); ax[0].fill_between(tc, curve.contra_lo, curve.contra_hi, alpha=.25)
ax[0].plot(tc, curve.ipsi_median, label="ipsilateral"); ax[0].fill_between(tc, curve.ipsi_lo, curve.ipsi_hi, alpha=.25)
ax[0].axvline(0, c="k", ls=":"); ax[0].axhline(0, c="grey", lw=.5); ax[0].set_xlabel("time from cue (s)"); ax[0].set_ylabel("mu power change from baseline (%), median over participants")
ax[0].legend(); ax[0].set_title("Mu (8-13 Hz) over C3/C4, 104 participants", fontsize=9)
ax[1].errorbar(cum.end_s, cum.mean_participant_accuracy, yerr=[cum.mean_participant_accuracy - cum.ci_lo, cum.ci_hi - cum.mean_participant_accuracy], marker="o", label="cumulative window from cue")
bn = dec[dec.kind == "bin"]; ax[1].errorbar((bn.start_s + bn.end_s) / 2, bn.mean_participant_accuracy, yerr=[bn.mean_participant_accuracy - bn.ci_lo, bn.ci_hi - bn.mean_participant_accuracy], marker="s", ls="--", label="separate time bins")
pc = dec[dec.kind == "pre-cue control"].iloc[0]; ax[1].scatter([-0.5], [pc.mean_participant_accuracy], c="k", marker="x", label="pre-cue control"); ax[1].legend(fontsize=7)
ax[1].axhline(.5, ls=":", c="grey"); ax[1].set_xlabel("post-cue EEG used (s)"); ax[1].set_ylabel("mean participant accuracy"); ax[1].set_title("Cross-subject CSP+LDA vs amount of EEG", fontsize=9)
fig.tight_layout(); fig.savefig(HERE / "figures" / "time_course_and_latency.png", dpi=140)
(HERE / "results" / "summary.md").write_text(
    f"# Time course and decision latency: results\n\nGenerated {datetime.datetime.now(datetime.UTC):%Y-%m-%d %H:%M} UTC by `analyse.py`; {len(subs)} participants, {len(y)} trials.\n\n"
    "## Group ERD time course (median over participants, 95% bootstrap CI)\n\n" + curve.round(2).to_markdown(index=False) +
    "\n\n## Cross-subject decoding vs window length\n\n" + dec.round(3).to_markdown(index=False) + "\n")
json.dump(dict(sampling_hz_decoding=80, generated=datetime.datetime.now(datetime.UTC).isoformat(), python=platform.python_version(), mne=mne.__version__,
               n_participants=len(subs), n_trials=int(len(y)), n_boot=NBOOT, seed=0, windows=WINS, csp_components=6), open(HERE / "results" / "run_info.json", "w"), indent=2)
