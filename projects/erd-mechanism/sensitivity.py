"""Sensitivity of the ERD-vs-accuracy finding to the choice of task window (analysis added after the main run).

Question: does the link between desynchronisation strength / lateralisation and EEGNet accuracy depend on which post-cue
window is used? The companion project (../erd-timecourse-latency) found decodable information concentrated in the first second,
so early windows are of particular interest. Same preprocessing and features as analyse.py. 12 tests, Holm-corrected.
Run: python sensitivity.py --raw-root <dir>
"""
import argparse
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats, signal
import mne
from mne.datasets import eegbci
mne.set_log_level("ERROR")
HERE = Path(__file__).resolve().parent; SRC = HERE.parent / "eeg-gnn-fyp" / "results" / "full_cohort"
ap = argparse.ArgumentParser(); ap.add_argument("--raw-root", required=True); RAW = Path(ap.parse_args().raw_root)
WINDOWS = [(0.5, 4.0), (0.5, 1.5), (1.0, 3.0), (2.0, 4.0)]; BASE = (-1.0, 0.0); MU = (8, 13); BETA = (13, 30)
rng = np.random.default_rng(0)
def bandlog(x, sf, band):
    f, p = signal.welch(x, fs=sf, nperseg=x.shape[-1], noverlap=0, window="hann", axis=-1); m = (f >= band[0]) & (f < band[1])
    return np.log10(p[..., m].mean(-1))
def auc(sc, y):
    r = stats.rankdata(sc); n1 = y.sum(); n0 = len(y) - n1; return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
subs = sorted(pd.read_csv(SRC / "deep" / "preds.csv").subject.unique()); rows = []
for s in subs:
    eps = []
    for r in (4, 8, 12):
        raw = mne.io.read_raw_edf(RAW / f"S{s:03d}" / f"S{s:03d}R{r:02d}.edf", preload=True); eegbci.standardize(raw); raw.filter(1.0, None, fir_design="firwin")
        ev, _ = mne.events_from_annotations(raw, event_id=dict(T1=2, T2=3))
        eps.append(mne.Epochs(raw, ev, dict(left=2, right=3), tmin=-1.0, tmax=4.0, baseline=None, preload=True, picks=["C3", "C4", "Cz"]))
    ep = mne.concatenate_epochs(eps); sf = ep.info["sfreq"]; t = ep.times; X = ep.get_data(); y = (ep.events[:, 2] == 3).astype(int)
    xb = X[..., (t >= BASE[0]) & (t < BASE[1])]; c3, c4 = ep.ch_names.index("C3"), ep.ch_names.index("C4")
    for a, b in WINDOWS:
        xt = X[..., (t >= a) & (t < b)]; n = min(xb.shape[-1], xt.shape[-1])
        # window lengths differ, so baseline and task each use their own Welch grid; log10 band power is comparable across lengths
        dm = bandlog(xt, sf, MU) - bandlog(xb, sf, MU); db = bandlog(xt, sf, BETA) - bandlog(xb, sf, BETA)
        rows.append(dict(subject=s, window=f"{a}-{b}", erd_mu=-dm[:, [c3, c4]].mean(), erd_beta=-db[:, [c3, c4]].mean(), lat_auc_mu=auc(dm[:, c4] - dm[:, c3], y)))
f = pd.DataFrame(rows)
acc = pd.concat([pd.read_csv(SRC / "deep" / "preds.csv")]).assign(ok=lambda d: (d.y_true == d.y_pred).astype(int))
acc = acc[acc.method == "eegnet"].groupby("subject").ok.mean().rename("eegnet")
out = []
for w, g in f.groupby("window"):
    d = g.set_index("subject").join(acc)
    for feat in ["erd_mu", "erd_beta", "lat_auc_mu"]:
        rho, p = stats.spearmanr(d[feat], d.eegnet); bs = [stats.spearmanr(d[feat].values[i], d.eegnet.values[i])[0] for i in (rng.integers(0, len(d), len(d)) for _ in range(2000))]
        out.append(dict(window_s=w, feature=feat, n=len(d), spearman_with_eegnet=rho, ci_lo=np.percentile(bs, 2.5), ci_hi=np.percentile(bs, 97.5), p=p))
o = pd.DataFrame(out); order = o.p.argsort().values; m = len(o); h = np.empty(m); run = 0
for rank, i in enumerate(order): run = max(run, min(1, (m - rank) * o.p.values[i])); h[i] = run
o["p_holm"] = h; o.to_csv(HERE / "results" / "window_sensitivity.csv", index=False); print(o.round(3).to_string())
