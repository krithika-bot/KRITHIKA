# Does a person's own brain signal explain how well a cross-subject decoder works for them?

**Question.** [`../subject-variability`](../subject-variability) showed that decoding accuracy varies widely between people and that different methods fail for the same people. This project asks why, using the raw EEG: do people with stronger or more lateralised mu/beta desynchronisation (ERD) during motor imagery, or a more prominent resting mu rhythm, get higher accuracy from a decoder that never saw them?

**Status: complete.** Run 17 Dec 2026 on the 104 participants of the decoding study (raw EDF files, runs 4/8/12, 312 files verified against MNE's SHA-256 registry by `../eeg-gnn-fyp/scripts/download_physionet_verified.py`).

## Hypotheses (written in `analyse.py` before the first run)
- **H1** Lateralised mu ERD (C4 minus C3, left vs right imagery) separates a person's trials better for people with higher accuracy.
- **H2** Stronger mu/beta ERD over sensorimotor cortex goes with higher accuracy.
- **H3** A more prominent resting mu rhythm goes with higher accuracy.

## Method
Per participant: epochs from -1 to 4 s around the cue at C3, C4 and Cz (1 Hz high-pass). Band power by Welch's method in a baseline window (-1 to 0 s) and a task window (0.5 to 4 s); mu 8-13 Hz, beta 13-30 Hz. Features: ERD strength (mean log10 power decrease at C3/C4), lateralisation AUC (how well C4-minus-C3 power change separates left from right trials), and resting mu prominence over 5-7 and 14-16 Hz. Each feature is correlated (Spearman, 95% bootstrap CI over participants, Holm correction over all 15 tests) with each participant's accuracy from the stored held-out predictions of EEGNet, CSP+LDA and band-power logistic regression.

## Findings (numbers from `results/`)

| Feature vs accuracy of | Spearman (95% CI) | Holm p |
|---|---|---|
| Mu ERD strength vs EEGNet | 0.28 (0.10-0.45) | 0.028 |
| Beta ERD strength vs EEGNet | 0.29 (0.12-0.45) | 0.028 |
| Lateralisation AUC (mu) vs EEGNet | 0.21 (0.02-0.40) | 0.083 |
| Resting mu prominence vs EEGNet | 0.23 (0.04-0.40) | 0.083 |
| Mu ERD strength vs CSP+LDA | 0.37 (0.18-0.53) | 0.002 |
| Resting mu prominence vs CSP+LDA | 0.37 (0.20-0.53) | 0.001 |

All 15 correlations are positive (0.20-0.37), as hypothesised. For EEGNet, ERD strength survives correction; lateralisation and resting mu prominence do not. Single-trial lateralisation is weak on average (mean AUC 0.53 for mu, 0.56 for beta; 60% and 73% of participants above 0.5). The nine participants at or below 55% EEGNet accuracy had weaker beta ERD than the rest (median -0.006 vs 0.044, uncorrected p = 0.023, one of five uncorrected comparisons, so treat it as a lead, not a result).

**Reading.** Part of why the decoder fails for some people is visible in their own signal: those with weaker desynchronisation are harder to decode. The effect is moderate (explaining a small share of the variance), so most of the variation between people is still unexplained.

## Limits
- CSP+LDA and the band-power model use the same mu/beta power as the features, so their correlations are partly built in; EEGNet is the cleaner test.
- Only C3, C4 and Cz, one baseline definition and one window; no spatial filtering and no sensitivity analysis over windows or bands.
- About 45 trials per person; correlational, so it does not show that ERD causes decodability.
- Public data from healthy volunteers; no clinical claim.
- No unit tests for the feature code; the rank-based AUC was checked against scikit-learn on random data.

## Reproduce
```bash
pip install -r requirements.txt
python ../eeg-gnn-fyp/scripts/download_physionet_verified.py --raw-root /data/raw --manifest /data/manifest.csv
python analyse.py --raw-root /data/raw      # about 1 minute on 2 CPUs
```
Evidence: `results/summary.md`, `results/correlations.csv`, `results/subject_features.csv`, `results/run_info.json`, `figures/erd_vs_accuracy.png`. The raw EDF files are not stored here.
