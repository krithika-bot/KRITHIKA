"""Does a person's own motor-imagery brain signal explain how well a cross-subject decoder works for them?

Hypotheses, written BEFORE the first run (they may be refuted):
  H1  Lateralised mu desynchronisation (C4 vs C3, left vs right imagery) separates a person's trials more clearly
      for people with higher EEGNet accuracy  -> positive Spearman between lateralisation AUC and accuracy.
  H2  Stronger mu/beta desynchronisation over sensorimotor cortex goes with higher accuracy -> positive Spearman.
  H3  A more prominent resting mu rhythm goes with higher accuracy -> positive Spearman.
  Tested against accuracy from EEGNet, CSP+LDA and band-power logistic regression; Holm correction over all tests.

Input : raw EEGMMIDB EDFs (runs 4, 8, 12; the same 104 participants as the decoding study), path given by --raw-root,
        and the stored held-out predictions in ../eeg-gnn-fyp.
Output: results/*.csv, results/summary.md, results/run_info.json, figures/*.png
Run   : python download (see README), then  python analyse.py --raw-root <dir containing S001/...>
"""
import argparse, datetime, hashlib, json, platform
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats, signal
import mne
from mne.datasets import eegbci
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
mne.set_log_level("ERROR")

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "eeg-gnn-fyp" / "results" / "full_cohort"
RUNS = (4, 8, 12)
BASE = (-1.0, 0.0); TASK = (0.5, 4.0)
MU = (8, 13); BETA = (13, 30); FLANK = [(5, 7), (14, 16)]
ap = argparse.ArgumentParser(); ap.add_argument("--raw-root", required=True); args = ap.parse_args()
RAW = Path(args.raw_root)
rng = np.random.default_rng(0)

def bandlog(x, sf, band):
    """x: (trials, ch, time) -> log10 mean Welch power in band, (trials, ch)."""
    f, p = signal.welch(x, fs=sf, nperseg=x.shape[-1], noverlap=0, window="hann", axis=-1)
    m = (f >= band[0]) & (f < band[1])
    return np.log10(p[..., m].mean(-1))

def auc(score, y):
    if len(set(y)) < 2: return np.nan
    r = stats.rankdata(score); n1 = y.sum(); n0 = len(y) - n1
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)

rows = []; subs = sorted(pd.read_csv(SRC / "deep" / "preds.csv").subject.unique())
for s in subs:
    tr = []
    for r in RUNS:
        raw = mne.io.read_raw_edf(RAW / f"S{s:03d}" / f"S{s:03d}R{r:02d}.edf", preload=True)
        eegbci.standardize(raw); raw.filter(1.0, None, fir_design="firwin")
        ev, _ = mne.events_from_annotations(raw, event_id=dict(T1=2, T2=3))
        ep = mne.Epochs(raw, ev, dict(left=2, right=3), tmin=BASE[0], tmax=TASK[1], baseline=None, preload=True, picks=["C3", "C4", "Cz"])
        tr.append(ep)
    ep = mne.concatenate_epochs(tr); sf = ep.info["sfreq"]; t = ep.times
    X = ep.get_data(); y = (ep.events[:, 2] == 3).astype(int)
    ib = (t >= BASE[0]) & (t < BASE[1]); it = (t >= TASK[0]) & (t < TASK[1])
    xb, xt = X[..., ib], X[..., it]
    # equalise window length so Welch frequency grids match
    n = min(xb.shape[-1], xt.shape[-1]); xb, xt = xb[..., :n], xt[..., :n]
    d_mu = bandlog(xt, sf, MU) - bandlog(xb, sf, MU)         # (trials, [C3, C4, Cz]) log-ratio; negative = desynchronisation
    d_be = bandlog(xt, sf, BETA) - bandlog(xb, sf, BETA)
    ch = ep.ch_names; c3, c4, cz = ch.index("C3"), ch.index("C4"), ch.index("Cz")
    lat_mu = d_mu[:, c4] - d_mu[:, c3]; lat_be = d_be[:, c4] - d_be[:, c3]
    pb = [bandlog(xb, sf, b) for b in [MU] + FLANK]
    prom = (pb[0] - 0.5 * (pb[1] + pb[2]))[:, [c3, c4, cz]].mean()   # resting mu prominence over flanking bands (log10)
    rows.append(dict(subject=s, n_trials=len(y),
                     erd_mu=-d_mu[:, [c3, c4]].mean(), erd_beta=-d_be[:, [c3, c4]].mean(),
                     lat_auc_mu=auc(lat_mu, y), lat_auc_beta=auc(lat_be, y), rest_mu_prominence=prom))
feat = pd.DataFrame(rows); feat.to_csv(HERE / "results" / "subject_features.csv", index=False)

# ---- decoder accuracy per participant (mean over seeds) from the stored predictions
df = pd.concat([pd.read_csv(SRC / "deep" / "preds.csv"), pd.read_csv(SRC / "classical" / "preds.csv")])
df["ok"] = (df.y_true == df.y_pred).astype(int)
acc = df[df.method.isin(["eegnet", "csp_lda", "bandpower_logreg"])].groupby(["subject", "method"]).ok.mean().unstack()
d = feat.set_index("subject").join(acc)
FEATS = ["lat_auc_mu", "lat_auc_beta", "erd_mu", "erd_beta", "rest_mu_prominence"]
res = []
for m in ["eegnet", "csp_lda", "bandpower_logreg"]:
    for f in FEATS:
        ok = d[[f, m]].dropna(); rho, p = stats.spearmanr(ok[f], ok[m])
        bs = []
        for _ in range(2000):
            i = rng.integers(0, len(ok), len(ok)); bs.append(stats.spearmanr(ok[f].values[i], ok[m].values[i])[0])
        res.append(dict(accuracy_of=m, feature=f, n=len(ok), spearman=rho, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p=p))
res = pd.DataFrame(res)
o = res.p.argsort().values; m_ = len(res); holm = np.empty(m_); run = 0
for rank, i in enumerate(o):
    run = max(run, min(1, (m_ - rank) * res.p.values[i])); holm[i] = run
res["p_holm"] = holm; res.to_csv(HERE / "results" / "correlations.csv", index=False)

low = d.eegnet <= 0.55
grp = pd.DataFrame([dict(feature=f, median_hard=d.loc[low, f].median(), median_rest=d.loc[~low, f].median(),
                         n_hard=int(low.sum()), mannwhitney_p=stats.mannwhitneyu(d.loc[low, f], d.loc[~low, f]).pvalue) for f in FEATS])
grp.to_csv(HERE / "results" / "hard_vs_rest.csv", index=False)
desc = feat[FEATS].describe().T; desc["frac_lat_auc_gt_0.5"] = np.nan
desc.loc["lat_auc_mu", "frac_lat_auc_gt_0.5"] = (feat.lat_auc_mu > 0.5).mean(); desc.loc["lat_auc_beta", "frac_lat_auc_gt_0.5"] = (feat.lat_auc_beta > 0.5).mean()
desc.to_csv(HERE / "results" / "feature_summary.csv")

fig, ax = plt.subplots(1, 3, figsize=(13, 4))
for a, f, ttl in zip(ax, ["lat_auc_mu", "erd_mu", "rest_mu_prominence"], ["Lateralised mu ERD (AUC)", "Mu desynchronisation (log10 ratio, bigger = stronger)", "Resting mu prominence (log10)"]):
    a.scatter(d[f], d.eegnet, s=14, c=np.where(low, "tab:red", "tab:blue"))
    a.set_xlabel(ttl, fontsize=8); a.set_ylabel("EEGNet accuracy"); a.axhline(0.55, ls=":", c="grey")
fig.suptitle("Per-participant brain signal vs cross-subject EEGNet accuracy (red = accuracy <= 55%)", fontsize=9); fig.tight_layout()
fig.savefig(HERE / "figures" / "erd_vs_accuracy.png", dpi=140)

tab = lambda t: t.round(3).to_markdown(index=False)
(HERE / "results" / "summary.md").write_text(
    f"# Brain signal vs decoder accuracy: results\n\nGenerated {datetime.datetime.now(datetime.UTC):%Y-%m-%d %H:%M} UTC by `analyse.py`. "
    f"{len(feat)} participants, runs 4/8/12, baseline {BASE} s, task window {TASK} s; mu {MU} Hz, beta {BETA} Hz.\n\n"
    "## Spearman correlation of each feature with participant accuracy (95% bootstrap CI over participants; Holm over 15 tests)\n\n" + tab(res) +
    "\n\n## Participants at or below 55% EEGNet accuracy vs the rest\n\n" + tab(grp) +
    "\n\n## Feature distributions\n\n" + desc.round(3).to_markdown() + "\n")
json.dump(dict(generated=datetime.datetime.now(datetime.UTC).isoformat(), python=platform.python_version(), mne=mne.__version__,
               numpy=np.__version__, scipy=__import__("scipy").__version__, n_participants=int(len(feat)), n_boot=2000, seed=0,
               manifest_sha256=None, bands=dict(mu=MU, beta=BETA), windows=dict(base=BASE, task=TASK),
               inputs={p: hashlib.sha256((SRC / p).read_bytes()).hexdigest() for p in ["deep/preds.csv", "classical/preds.csv"]}),
          open(HERE / "results" / "run_info.json", "w"), indent=2)
print(res.round(3).to_string()); print(grp.round(3).to_string()); print(desc.round(3).to_string())
