"""Sweep electrode geometry and current ratio; report how deep the modulation peaks relative to the surface.
Run: python run_sweep.py   (about 20 s)"""
import json, platform, sys, datetime
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from ti_model import pair_field, electrode, modulation, amplitude

HERE = Path(__file__).resolve().parent
N = 241; L = 1.1
xs = np.linspace(-L, L, N); X, Y = np.meshgrid(xs, xs); R = np.hypot(X, Y)
INSIDE = R <= 1.0
DEEP = R <= 0.5                     # 'deep zone' = inner quarter of the area
SURF = (R >= 0.85) & INSIDE        # 'surface zone' near the boundary electrodes

def run(ang1, ang2, ratio, sep=180.0):
    """Pair 1 at angles (ang1, ang1+sep), pair 2 at (ang2, ang2+sep); current of pair 2 = ratio * pair 1."""
    p1 = (electrode(ang1), electrode(ang1 + sep)); p2 = (electrode(ang2), electrode(ang2 + sep))
    near = np.zeros_like(R, bool)
    for e in p1 + p2: near |= np.hypot(X - e[0], Y - e[1]) < 0.15       # finite electrode size: mask 0.15 around each
    E1 = pair_field(X, Y, p1[0], p1[1], 1.0); E2 = pair_field(X, Y, p2[0], p2[1], ratio)
    M = modulation(E1, E2); A1 = amplitude(E1)
    surf = SURF & ~near; c = N // 2
    m_s, a_s = M[surf].max(), A1[surf].max()
    return dict(M=M, near=near,
        ti_center_over_surface=M[c, c] / m_s, conv_center_over_surface=A1[c, c] / a_s,
        ti_area_deep_ge_90pct_of_surface=float((M[DEEP] >= 0.9 * m_s).mean()),
        conv_area_deep_ge_90pct_of_surface=float((A1[DEEP] >= 0.9 * a_s).mean()),
        ti_deep_max_over_surface=M[DEEP].max() / m_s)

rows = []
for sep_axes in (30, 45, 60, 75, 90):                      # sweep 1: angle between the two electrode axes, equal currents
    r = run(0, sep_axes, 1.0); rows.append(dict(sweep="axis angle (deg)", value=sep_axes, **{k: v for k, v in r.items() if k not in ("M", "near")}))
for ratio in (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 4.0):        # sweep 2: current ratio, perpendicular axes
    r = run(0, 90, ratio); rows.append(dict(sweep="current ratio I2/I1", value=ratio, **{k: v for k, v in r.items() if k not in ("M", "near")}))
df = pd.DataFrame(rows); df.to_csv(HERE / "results" / "sweep.csv", index=False)

# figure: maps for the symmetric perpendicular case and a steered case
fig, ax = plt.subplots(1, 3, figsize=(14, 4.4))
for a, (ratio, title) in zip(ax[:2], [(1.0, "TI modulation, equal currents"), (2.0, "TI modulation, I2 = 2 x I1")]):
    r = run(0, 90, ratio); M = np.where(INSIDE, r["M"], np.nan); M = np.where(r["near"], np.nan, M)
    im = a.imshow(M, extent=[-L, L, -L, L], origin="lower", vmax=np.nanpercentile(M, 99)); a.set_title(title)
    for ang in (0, 180, 90, 270): e = electrode(ang); a.plot(*e, "r^", ms=7)
    plt.colorbar(im, ax=a, fraction=0.046, label="modulation (arb. units)")
s = df[df.sweep == "axis angle (deg)"]
ax[2].plot(s.value, s.ti_center_over_surface, "o-", label="TI modulation"); ax[2].plot(s.value, s.conv_center_over_surface, "s-", label="single pair amplitude")
ax[2].set_xlabel("angle between the two electrode axes (deg)"); ax[2].set_ylabel("value at centre / maximum near surface"); ax[2].set_ylim(0, 1.1); ax[2].legend()
ax[2].set_title("Centre relative to surface (point-source model)")
plt.tight_layout(); plt.savefig(HERE / "figures" / "ti_maps_and_selectivity.png", dpi=160); plt.close()

json.dump(dict(script="run_sweep.py", python=sys.version.split()[0], platform=platform.platform(), numpy=np.__version__,
               utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), grid=dict(N=N, half_width=L),
               zones=dict(deep="r<=0.5", surface="0.85<=r<=1.0, excluding 0.15 around each electrode")), open(HERE / "results" / "run_info.json", "w"), indent=2)
print(df.round(3).to_string(index=False))
