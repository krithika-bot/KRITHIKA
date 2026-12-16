"""Can a cross-subject motor-imagery decoder tell when it is likely to be wrong?

Input : held-out per-trial predictions (with class-1 probability) of the EEGMMIDB
        full-cohort study in ../eeg-gnn-fyp (participant-wise 5-fold CV, seeds 0-2).
Output: results/*.csv, results/summary.md, results/run_info.json, figures/*.png
Run   : python analyse.py   (predictions only; ~20 s)
"""
import hashlib, json, platform, sys, datetime
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "eeg-gnn-fyp" / "results" / "full_cohort"
RNG = np.random.default_rng(0)
METHODS = ["eegnet", "csp_lda", "bandpower_logreg"]
COVERAGE = [1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2]
NB = 2000

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

df = pd.concat([pd.read_csv(SRC / "deep" / "preds.csv"), pd.read_csv(SRC / "classical" / "preds.csv")], ignore_index=True)
df = df[df.method.isin(METHODS)].copy()
df["ok"] = (df.y_true == df.y_pred).astype(int)
df["conf"] = np.maximum(df.y_prob, 1 - df.y_prob)
# the stored label must agree with the stored probability, otherwise "confidence" is meaningless
agree = ((df.y_prob > 0.5).astype(int) == df.y_pred).groupby(df.method).mean()
assert (agree > 0.99).all(), agree

def ece(conf, ok, bins=10):
    edges = np.linspace(0.5, 1.0, bins + 1); idx = np.clip(np.digitize(conf, edges) - 1, 0, bins - 1); e = 0.0
    for b in range(bins):
        m = idx == b
        if m.any(): e += m.mean() * abs(ok[m].mean() - conf[m].mean())
    return e

def acc_at_coverage(g, cov):
    g = g.sort_values("conf", ascending=False); k = max(1, int(round(cov * len(g)))); return g.ok.iloc[:k].mean()

# ---- 1. calibration
cal = []
for m in METHODS:
    for sd in (0, 1, 2):
        g = df[(df.method == m) & (df.seed == sd)]
        cal.append(dict(method=m, seed=sd, accuracy=g.ok.mean(), mean_confidence=g.conf.mean(),
                        brier=((g.y_prob - g.y_true) ** 2).mean(), ece=ece(g.conf.values, g.ok.values)))
cal = pd.DataFrame(cal).groupby("method").mean(numeric_only=True).drop(columns="seed").loc[METHODS]
cal.to_csv(HERE / "results" / "calibration.csv")

# ---- 2. accuracy if the decoder abstains on its least confident trials
subs = np.sort(df.subject.unique())
rows = []
for m in METHODS:
    g = df[df.method == m]
    per = {c: [] for c in COVERAGE}                       # per subject, mean over seeds
    for s in subs:
        gs = g[g.subject == s]
        for c in COVERAGE:
            per[c].append(np.mean([acc_at_coverage(gs[gs.seed == sd], c) for sd in (0, 1, 2)]))
    for c in COVERAGE:
        v = np.array(per[c]); bs = [v[RNG.integers(0, len(v), len(v))].mean() for _ in range(NB)]
        rows.append(dict(method=m, coverage=c, accuracy=v.mean(), ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5)))
sel = pd.DataFrame(rows); sel.to_csv(HERE / "results" / "selective_accuracy.csv", index=False)
# pooled-over-people version (the ordering is done across all people)
pool = []
for m in METHODS:
    for sd in (0, 1, 2):
        g = df[(df.method == m) & (df.seed == sd)]
        for c in COVERAGE: pool.append(dict(method=m, seed=sd, coverage=c, accuracy=acc_at_coverage(g, c)))
pool = pd.DataFrame(pool).groupby(["method", "coverage"]).accuracy.mean().reset_index()
pool.to_csv(HERE / "results" / "selective_accuracy_pooled.csv", index=False)

# ---- 3. can mean confidence flag people the decoder fails for, without labels?
sj = []
for m in METHODS:
    g = df[df.method == m].groupby("subject").agg(acc=("ok", "mean"), conf=("conf", "mean"))
    r, p = stats.spearmanr(g.conf, g.acc); v = []
    for _ in range(NB):
        i = RNG.integers(0, len(g), len(g)); v.append(stats.spearmanr(g.conf.values[i], g.acc.values[i])[0])
    low = g.conf <= g.conf.quantile(0.2)
    y = (g.acc <= 0.55).astype(int)
    auc = roc_auc_score(y, -g.conf) if 0 < y.sum() < len(y) else np.nan
    sj.append(dict(method=m, spearman_conf_vs_acc=r, ci_lo=np.percentile(v, 2.5), ci_hi=np.percentile(v, 97.5), p=p,
                   acc_lowest_conf_20pct=g.acc[low].mean(), acc_rest=g.acc[~low].mean(),
                   n_subjects_acc_le_55=int(y.sum()), auc_flag_acc_le_55=auc))
sj = pd.DataFrame(sj); sj.to_csv(HERE / "results" / "subject_triage.csv", index=False)

# ---- figures
fig, ax = plt.subplots(1, 3, figsize=(14, 4.1))
g = df[(df.method == "eegnet")]; edges = np.linspace(0.5, 1.0, 11); mids = (edges[:-1] + edges[1:]) / 2
idx = np.clip(np.digitize(g.conf, edges) - 1, 0, 9)
ax[0].plot([.5, 1], [.5, 1], "k:"); ax[0].plot(mids, [g.ok[idx == b].mean() if (idx == b).any() else np.nan for b in range(10)], "o-")
ax[0].set_xlabel("stated confidence"); ax[0].set_ylabel("observed accuracy"); ax[0].set_title(f"EEGNet calibration (ECE {cal.loc['eegnet','ece']:.3f})")
for m in METHODS:
    s = sel[sel.method == m]; ax[1].plot(s.coverage, s.accuracy, "o-", label=m)
ax[1].invert_xaxis(); ax[1].set_xlabel("fraction of trials kept (most confident first)"); ax[1].set_ylabel("accuracy on kept trials")
ax[1].set_title("Abstaining on doubtful trials"); ax[1].legend()
t = df[df.method == "eegnet"].groupby("subject").agg(acc=("ok", "mean"), conf=("conf", "mean"))
ax[2].scatter(t.conf, t.acc, s=14); r = sj.set_index("method").loc["eegnet"]
ax[2].set_xlabel("participant's mean confidence (no labels needed)"); ax[2].set_ylabel("participant accuracy")
ax[2].set_title(f"Confidence vs accuracy per person (rho {r.spearman_conf_vs_acc:.2f})")
plt.tight_layout(); plt.savefig(HERE / "figures" / "confidence_summary.png", dpi=160); plt.close()

s100 = sel[(sel.coverage == 1.0)].set_index("method"); s50 = sel[(sel.coverage == 0.5)].set_index("method"); s30 = sel[(sel.coverage == 0.3)].set_index("method")
md = ["# Can the decoder tell when it is wrong? Results\n",
      f"Generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC by `analyse.py` from the held-out predictions of the full-cohort EEGMMIDB study (104 participants, participant-wise 5-fold CV, 3 seeds).\n",
      "Check performed before analysis: the stored predicted label agrees with the stored probability for more than 99% of trials in every method.\n",
      "## Calibration (mean over seeds)\n", cal.round(3).to_markdown(), "\n",
      "## Accuracy when keeping only the most confident trials (mean per person, 95% bootstrap CI over people)\n",
      sel.round(3).to_markdown(index=False), "\n",
      f"EEGNet: {s100.loc['eegnet','accuracy']:.3f} on all trials, {s50.loc['eegnet','accuracy']:.3f} on the most confident half, {s30.loc['eegnet','accuracy']:.3f} on the most confident 30%.\n",
      "## Can mean confidence flag hard participants without labels?\n", sj.round(3).to_markdown(index=False), "\n",
      "## Limits\n- Confidence here is the model's own probability; no post-hoc recalibration was applied.\n"
      "- Pooled coverage curves are in `results/selective_accuracy_pooled.csv`. Trial order within a session is not modelled, so abstention is evaluated offline, not in a closed loop.\n"
      "- The 'hard participant' flag uses accuracy <= 55% on about 45 trials, so its group is small and the AUC is imprecise.\n"
      "- Healthy volunteers, public data; nothing here shows the result transfers to patients.\n"]
(HERE / "results" / "summary.md").write_text("\n".join(md))
json.dump(dict(script="analyse.py", python=sys.version.split()[0], platform=platform.platform(), numpy=np.__version__, pandas=pd.__version__,
               utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               input_sha256={p.parent.name + "/" + p.name: sha(p) for p in [SRC/"deep"/"preds.csv", SRC/"classical"/"preds.csv"]},
               bootstrap=dict(n=NB, seed=0)), open(HERE / "results" / "run_info.json", "w"), indent=2)
print((HERE / "results" / "summary.md").read_text())
