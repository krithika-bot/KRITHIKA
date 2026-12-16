"""Individual differences in cross-subject motor-imagery decoding.

Input : held-out per-trial predictions of the EEGMMIDB full-cohort study
        (participant-wise 5-fold CV, seeds 0-2), stored in ../eeg-gnn-fyp.
Output: results/*.csv, results/summary.md, results/run_info.json, figures/*.png
Run   : python analyse.py   (no raw EEG needed; ~10 s)
"""
import hashlib, json, platform, sys, datetime
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "eeg-gnn-fyp" / "results" / "full_cohort"
RNG = np.random.default_rng(0)
NBOOT = 10000
METHODS = ["eegnet", "csp_lda", "bandpower_logreg", "gcn_identity", "gcn_distance"]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

deep = pd.read_csv(SRC / "deep" / "preds.csv")
clas = pd.read_csv(SRC / "classical" / "preds.csv")
df = pd.concat([deep, clas], ignore_index=True)
df = df[df.method.isin(METHODS)].copy()
df["ok"] = (df.y_true == df.y_pred).astype(int)

# ---- integrity check: headline numbers must reproduce the published summary.csv
summ = pd.read_csv(SRC / "summary.csv").set_index("method")
chk = []
for m in METHODS:
    mine = df[df.method == m].groupby("subject").ok.mean().mean()
    ref = float(summ.loc[m, "subject_acc"])
    chk.append(dict(method=m, recomputed=round(mine, 4), summary_csv=ref, match=abs(mine - ref) < 0.0015))
chk = pd.DataFrame(chk); chk.to_csv(HERE / "results" / "integrity_check.csv", index=False)
assert chk.match.all(), chk

# ---- per-subject accuracy (mean over seeds) and per seed
ps = df.groupby(["method", "subject", "seed"]).ok.mean().rename("acc").reset_index()
acc = ps.groupby(["method", "subject"]).acc.mean().unstack(0)          # subject x method
acc.to_csv(HERE / "results" / "per_subject_accuracy.csv")

def boot_ci(x, f=np.mean):
    x = np.asarray(x); idx = RNG.integers(0, len(x), (NBOOT, len(x)))
    v = np.array([f(x[i]) for i in idx]); return np.percentile(v, [2.5, 97.5])

# ---- 1. spread of accuracy across people
rows = []
for m in METHODS:
    a = acc[m].values
    lo, hi = boot_ci(a)
    # subjects clearly above chance: exact one-sided binomial on seed-0 predictions, n trials per subject
    s0 = df[(df.method == m)]
    cnt = []
    for sd in (0, 1, 2):
        g = s0[s0.seed == sd].groupby("subject").ok.agg(["sum", "count"])
        p = np.array([stats.binomtest(int(r["sum"]), int(r["count"]), 0.5, alternative="greater").pvalue for _, r in g.iterrows()])
        cnt.append(int((p < 0.05).sum()))
    srt = np.sort(a)[::-1]; q = len(a) // 4
    rows.append(dict(method=m, mean=a.mean(), ci_lo=lo, ci_hi=hi, median=np.median(a),
                     p10=np.percentile(a, 10), p90=np.percentile(a, 90),
                     n_at_or_below_55=int((a <= 0.55).sum()), n_at_or_above_80=int((a >= 0.80).sum()),
                     n_sig_above_chance_min=min(cnt), n_sig_above_chance_max=max(cnt),
                     trials_per_subject=int(s0[s0.seed == 0].groupby("subject").size().median()),
                     top_quartile_share_of_correct=srt[:q].sum() / srt.sum()))
spread = pd.DataFrame(rows); spread.to_csv(HERE / "results" / "spread.csv", index=False)

# ---- 2. do the same people fail under different methods?
agree = []
for a_, b_ in [("eegnet", "csp_lda"), ("eegnet", "bandpower_logreg"), ("eegnet", "gcn_identity"), ("csp_lda", "bandpower_logreg")]:
    r, p = stats.spearmanr(acc[a_], acc[b_])
    # bootstrap CI over subjects
    n = len(acc); vals = []
    A, B = acc[a_].values, acc[b_].values
    for _ in range(2000):
        i = RNG.integers(0, n, n); vals.append(stats.spearmanr(A[i], B[i])[0])
    agree.append(dict(a=a_, b=b_, spearman=r, ci_lo=np.percentile(vals, 2.5), ci_hi=np.percentile(vals, 97.5), p=p))
agree = pd.DataFrame(agree); agree.to_csv(HERE / "results" / "method_agreement.csv", index=False)

# ---- 3. is the per-person accuracy a stable trait? (agreement between seeds)
rel = []
for m in METHODS:
    w = ps[ps.method == m].pivot(index="subject", columns="seed", values="acc")
    rs = [stats.spearmanr(w[i], w[j])[0] for i, j in [(0, 1), (0, 2), (1, 2)]]
    rbar = float(np.mean(rs)); sb = 3 * rbar / (1 + 2 * rbar)           # Spearman-Brown for 3 seeds
    rel.append(dict(method=m, mean_between_seed_spearman=rbar, spearman_brown_3_seeds=sb))
rel = pd.DataFrame(rel); rel.to_csv(HERE / "results" / "seed_reliability.csv", index=False)

# ---- 4. people who fail under every method
hard = acc[(acc[["eegnet", "csp_lda", "bandpower_logreg"]] <= 0.55).all(axis=1)]
hard.to_csv(HERE / "results" / "hard_subjects.csv")
easy = acc[(acc[["eegnet", "csp_lda", "bandpower_logreg"]] >= 0.70).all(axis=1)]

# ---- figures
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
for m, c in zip(["eegnet", "csp_lda", "bandpower_logreg"], ["C0", "C1", "C2"]):
    ax[0].plot(np.sort(acc[m].values)[::-1], label=m, color=c)
ax[0].axhline(0.5, ls="--", c="grey"); ax[0].set_xlabel("participants, ranked"); ax[0].set_ylabel("held-out accuracy")
ax[0].set_title("Accuracy differs widely between people"); ax[0].legend()
ax[1].scatter(acc.csp_lda, acc.eegnet, s=14); ax[1].plot([.3, 1], [.3, 1], "k:", lw=1)
ax[1].set_xlabel("CSP+LDA accuracy"); ax[1].set_ylabel("EEGNet accuracy")
r = agree.iloc[0]; ax[1].set_title(f"Same people are hard for both (rho = {r.spearman:.2f})")
plt.tight_layout(); plt.savefig(HERE / "figures" / "subject_spread.png", dpi=160); plt.close()

# ---- report
def f(x): return f"{x:.3f}"
e = spread.set_index("method").loc["eegnet"]
md = ["# Individual differences in cross-subject decoding: results\n",
      f"Generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC by `analyse.py` from the held-out predictions of the full-cohort EEGMMIDB study (104 participants, participant-wise 5-fold CV, seeds 0-2).\n",
      "## Integrity check\nRecomputed per-participant mean accuracy matches `summary.csv` for every method (see `results/integrity_check.csv`).\n",
      "## Spread across people\n", spread.round(3).to_markdown(index=False), "\n",
      f"EEGNet: mean {f(e['mean'])} (95% CI {f(e.ci_lo)}-{f(e.ci_hi)}), 10th to 90th percentile {f(e.p10)}-{f(e.p90)}. "
      f"{int(e.n_at_or_below_55)} of 104 participants are at or below 55%; {int(e.n_at_or_above_80)} are at or above 80%. "
      f"With about {int(e.trials_per_subject)} trials per person, a one-sided binomial test at 0.05 flags {int(e.n_sig_above_chance_min)}-{int(e.n_sig_above_chance_max)} participants (range over seeds) as above chance.\n",
      "## Do the same people fail under different methods?\n", agree.round(3).to_markdown(index=False), "\n",
      "## How stable is a person's accuracy across training-set resamplings (seeds)?\n", rel.round(3).to_markdown(index=False), "\n",
      f"## Participants at or below 55% under all of EEGNet, CSP+LDA and band-power: {len(hard)}\n",
      f"Participants at or above 70% under all three: {len(easy)}. IDs of the hard group are in `results/hard_subjects.csv`.\n",
      "## Limits\n- About 45 trials per person, so single-person accuracies are noisy; conclusions rest on group patterns.\n"
      "- Only predictions were analysed. Why a person is hard (signal quality, mu/beta reactivity, strategy) needs the raw EEG; see the follow-up in `../erd-mechanism`.\n"
      "- Seeds differ in the training sets, not in the test trials, so seed agreement measures training-set sensitivity, not test-retest reliability of the person.\n"]
(HERE / "results" / "summary.md").write_text("\n".join(md))
json.dump(dict(script="analyse.py", python=sys.version.split()[0], platform=platform.platform(),
               numpy=np.__version__, pandas=pd.__version__, scipy=__import__("scipy").__version__,
               utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               input_sha256={p.name + ":" + p.parent.name: sha(p) for p in [SRC/"deep"/"preds.csv", SRC/"classical"/"preds.csv", SRC/"summary.csv"]},
               bootstrap=dict(n=NBOOT, seed=0)), open(HERE / "results" / "run_info.json", "w"), indent=2)
print(open(HERE / "results" / "summary.md").read())
