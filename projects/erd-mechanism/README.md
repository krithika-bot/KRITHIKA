# Does a person's own brain signal explain how well a cross-subject decoder works for them?

**Question.** [`../subject-variability`](../subject-variability) showed that decoding accuracy varies widely between people and that different methods fail for the same people. This project asks why, using the raw EEG: do people with stronger or more lateralised mu/beta desynchronisation (ERD) during motor imagery, or a more prominent resting mu rhythm, get higher accuracy from a decoder that never saw them?

**Status: complete.** Run 17 Dec 2026 on the 104 participants of the decoding study (raw EDF files, runs 4/8/12, 312 files verified against MNE's SHA-256 registry by `../eeg-gnn-fyp/scripts/download_physionet_verified.py`).

## Hypotheses (written in `analyse.py` before the first run)
- **H1** Lateralised mu ERD (C4 minus C3, left vs right imagery) separates a person's trials better for people with higher accuracy.
- **H2** Stronger mu/beta ERD over sensorimotor cortex goes with higher accuracy.
- **H3** A more prominent resting mu rhythm goes with higher accuracy.

## Method
Per participant: epochs around the cue at C3, C4 and Cz (1 Hz high-pass). Band power by Welch's method in a baseline window (-1 to 0 s) and a **1-second task window (0.5 to 1.5 s after the cue)**; mu 8-13 Hz, beta 13-30 Hz. Features: ERD strength (mean log10 power decrease at C3/C4), lateralisation AUC (how well the C4-minus-C3 power change separates left from right trials), and resting mu prominence over 5-7 and 14-16 Hz. Each feature is correlated (Spearman, 95% bootstrap CI over participants, Holm correction over all 15 tests) with each participant's accuracy from the stored held-out predictions of EEGNet, CSP+LDA and band-power logistic regression.

> **Correction made during the project.** The first version of this README and its summary said the task window was 0.5 to 4 s. The code had silently cut the task window to its first second to match the 1-s baseline, so the analysis actually used 0.5 to 1.5 s. The code now states the window explicitly (numbers changed by less than 0.01), and `sensitivity.py` was added to test the other windows.

## Findings (numbers from `results/`)

Main analysis (0.5-1.5 s window):

| Feature vs accuracy of | Spearman (95% CI) | Holm p |
|---|---|---|
| Mu ERD strength vs EEGNet | 0.28 (0.10-0.45) | 0.030 |
| Beta ERD strength vs EEGNet | 0.29 (0.11-0.45) | 0.030 |
| Lateralisation AUC (mu) vs EEGNet | 0.21 (0.02-0.40) | 0.072 |
| Resting mu prominence vs EEGNet | 0.23 (0.04-0.40) | 0.072 |
| Mu ERD strength vs CSP+LDA | 0.37 (0.18-0.53) | 0.002 |
| Resting mu prominence vs CSP+LDA | 0.37 (0.20-0.53) | 0.001 |

All 15 correlations are positive (0.20-0.37), as hypothesised. Single-trial lateralisation is weak on average (mean AUC 0.53 for mu, 0.56 for beta; 60% and 74% of participants above 0.5). The nine participants at or below 55% EEGNet accuracy had weaker beta ERD than the rest (median -0.006 vs 0.044, uncorrected p = 0.024, one of five uncorrected comparisons, so a lead, not a result).

Sensitivity to the task window (EEGNet accuracy only; `results/window_sensitivity.csv`; 12 tests, Holm within that analysis):

| Window | Mu ERD | Beta ERD | Mu lateralisation AUC |
|---|---|---|---|
| 0.5-1.5 s | 0.28, Holm p = 0.024 | 0.29, p = 0.023 | 0.21, p = 0.16 |
| 0.5-4 s | 0.17, p = 0.23 | 0.28, p = 0.024 | 0.35, p = 0.004 |
| 1-3 s | 0.18, p = 0.23 | 0.30, p = 0.018 | 0.32, p = 0.012 |
| 2-4 s | 0.11, p = 0.27 | 0.19, p = 0.23 | 0.32, p = 0.012 |

**Reading.** Beta ERD strength is associated with EEGNet accuracy in the early and middle windows; mu ERD strength only in the first second. Lateralisation, weak in the first second, becomes the strongest association once later time is included (0.32-0.35), consistent with EEGNet using the whole 4-s trial. So the specific feature that matters depends on the window, and the sign is consistent throughout. The effect is moderate: most of the variation between people is still unexplained.

## Limits
- The window was fixed implicitly at first; the sensitivity analysis was added after noticing this. Treat the main table as one of several reasonable choices.
- CSP+LDA and the band-power model use the same mu/beta power as the features, so their correlations are partly built in; EEGNet is the cleaner test.
- Only C3, C4 and Cz, no spatial filtering; about 45 trials per person; correlational, so it does not show that ERD causes decodability.
- `sensitivity.py` epochs trials up to 4 s, which drops a few trials near recording ends, so its 0.5-1.5 s row differs from the main table in the third decimal.
- Public data from healthy volunteers; no clinical claim. No unit tests for the feature code; the rank-based AUC was checked against scikit-learn on random data.

## Reproduce
```bash
pip install -r requirements.txt
python ../eeg-gnn-fyp/scripts/download_physionet_verified.py --raw-root /data/raw --manifest /data/manifest.csv
python analyse.py --raw-root /data/raw        # about 1 minute on 2 CPUs
python sensitivity.py --raw-root /data/raw    # about 30 s
```
Evidence: `results/summary.md`, `results/correlations.csv`, `results/window_sensitivity.csv`, `results/subject_features.csv`, `results/run_info.json`, `figures/erd_vs_accuracy.png`. The raw EDF files are not stored here.
