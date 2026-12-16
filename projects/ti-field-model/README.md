# Temporal interference in a transparent point-source model

**Question.** Using the simplest field model that is still physically meaningful, how much does temporal interference (TI) reduce the penalty of depth compared with one conventional electrode pair, and how do electrode geometry and current ratio change it?

**Status: complete (simulation).** Run date 16 Dec 2026. This is a teaching and analysis model, not a head model and not a device design. No biological effect is simulated.

## Model
Infinite, homogeneous 2D conductor; each electrode is a point current source (`E = I/(2πσ)·(x−xs)/|x−xs|²`). Two electrode pairs run at nearby frequencies f1 and f2. Along a direction n the envelope of `E1·n cos(2πf1t) + E2·n cos(2πf2t)` has peak-to-peak size `2·min(|E1·n|, |E2·n|)`; the modulation at a point is the maximum over directions. A conventional pair is scored by its field amplitude. Details and the unverified-against-paper caveat: see `ti_model.py`.

## Verification (`tests/test_ti.py`, 4 tests, all pass)
- The envelope formula matches the Hilbert-transform envelope of simulated 1000 Hz and 1010 Hz waveforms to within 2% for four amplitude pairs.
- The field of a symmetric pair is even under point reflection.
- A single pair produces zero modulation.
- Perpendicular equal pairs give √2 times one pair's amplitude at the centre.

## Findings (`results/sweep.csv`, `figures/ti_maps_and_selectivity.png`)

| Setting (unit-radius region, electrodes on the boundary) | TI modulation at centre / maximum near surface | Single pair amplitude at centre / maximum near surface |
|---|---|---|
| Axes 90° apart, equal currents | 0.887 | 0.278 |
| Axes 60° apart | 0.805 | 0.278 |
| Axes 30° apart | 0.493 | 0.278 |
| Axes 90° apart, current ratio 0.5 | 0.704 | 0.278 |
| Axes 90° apart, current ratio 0.25 | 0.424 | 0.278 |

For perpendicular axes and equal currents, 69% of the inner half-radius region has modulation at least 90% of the near-surface maximum, against 0% for a single pair. The modulation map has four lobes between the electrode axes rather than one central focus (see the figure); changing the current ratio moves the lobes.

**Reading.** In this model TI removes most of the depth penalty of a conventional pair, but it does not by itself create a single deep focus. A focal target depends on geometry, current ratio and tissue structure that this model leaves out.

## Limits
- No skull, scalp, boundary or anatomy; no neuron response model. Absolute values are in arbitrary units; only ratios are used.
- The envelope formula is the standard result for collinear components and is checked numerically here; check it against the primary TI literature before quoting it.
- Not evidence about safety or efficacy.

## Reproduce
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python run_sweep.py     # about 20 s
```
