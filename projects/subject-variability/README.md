# Individual differences in cross-subject motor-imagery decoding

**Question.** A decoder that never saw a person reaches 70.1% mean accuracy on average (EEGNet, 104 PhysioNet participants). How is that average spread across people, do the same people fail under different methods, and is the pattern stable?

**Status: complete (predictions-level analysis).** Run date 16 Dec 2026. No raw EEG is used; the input is the held-out per-trial predictions already stored in [`../eeg-gnn-fyp/results/full_cohort`](../eeg-gnn-fyp/results/full_cohort).

## Findings (all numbers from `results/`)

| Finding | Number |
|---|---|
| EEGNet mean participant accuracy, recomputed from raw predictions | 0.701 (95% CI 0.679–0.724), matches `summary.csv` |
| Spread of EEGNet across people | 10th–90th percentile 0.563–0.867; 21 people ≥ 80%, 9 people ≤ 55% |
| CSP+LDA | 41 of 104 people at or below 55% |
| Do the same people fail under different methods? | EEGNet vs CSP+LDA Spearman 0.648 (0.502–0.759); EEGNet vs band-power 0.417; CSP+LDA vs band-power 0.589 |
| Stability across seeds (Spearman–Brown, 3 seeds) | EEGNet 0.918; CSP+LDA 0.964 |
| Hard for every method (≤ 55% under EEGNet, CSP+LDA and band-power) | 5 participants (IDs 28, 39, 63, 66, 109); easy for all three (≥ 70%): 8 |

**Reading.** Accuracy is a property of the person as well as the model: methods with different assumptions tend to fail for the same people. The mean hides a wide range, which matters for any assistive use where one person's reliability counts more than the average.

## Limits
- About 45 trials per person, so single-person numbers are noisy; the claims rest on group patterns.
- Seeds change the training folds but every person is tested on the same trials, so seed agreement is not test–retest reliability.
- Predictions only. *Why* a person is hard (signal quality, mu/beta reactivity, strategy) needs the raw EEG; the follow-up in [`../erd-mechanism`](../erd-mechanism) relates per-person accuracy to event-related desynchronisation in the raw EEG.
- Healthy volunteers, one public dataset, one task.

## Reproduce
```bash
pip install -r requirements.txt
python analyse.py          # about 10 s; asserts that recomputed accuracies equal summary.csv
```
Evidence: `results/summary.md`, `results/*.csv`, `results/run_info.json` (software versions and SHA-256 of the three input files), `figures/subject_spread.png`.
