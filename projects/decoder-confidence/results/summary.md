# Can the decoder tell when it is wrong? Results

Generated 2026-12-18 09:55 UTC by `analyse.py` from the held-out predictions of the full-cohort EEGMMIDB study (104 participants, participant-wise 5-fold CV, 3 seeds).

Check performed before analysis: the stored predicted label agrees with the stored probability for more than 99% of trials in every method.

## Calibration (mean over seeds)

| method           |   accuracy |   mean_confidence |   brier |   ece |
|:-----------------|-----------:|------------------:|--------:|------:|
| eegnet           |      0.701 |             0.675 |   0.196 | 0.036 |
| csp_lda          |      0.619 |             0.634 |   0.233 | 0.025 |
| bandpower_logreg |      0.583 |             0.648 |   0.247 | 0.066 |


## Accuracy when keeping only the most confident trials (mean per person, 95% bootstrap CI over people)

| method           |   coverage |   accuracy |   ci_lo |   ci_hi |
|:-----------------|-----------:|-----------:|--------:|--------:|
| eegnet           |        1   |      0.701 |   0.678 |   0.724 |
| eegnet           |        0.8 |      0.739 |   0.714 |   0.763 |
| eegnet           |        0.6 |      0.778 |   0.753 |   0.803 |
| eegnet           |        0.5 |      0.802 |   0.775 |   0.827 |
| eegnet           |        0.4 |      0.821 |   0.796 |   0.847 |
| eegnet           |        0.3 |      0.839 |   0.81  |   0.864 |
| eegnet           |        0.2 |      0.86  |   0.832 |   0.885 |
| csp_lda          |        1   |      0.619 |   0.595 |   0.644 |
| csp_lda          |        0.8 |      0.65  |   0.623 |   0.679 |
| csp_lda          |        0.6 |      0.685 |   0.655 |   0.714 |
| csp_lda          |        0.5 |      0.706 |   0.676 |   0.737 |
| csp_lda          |        0.4 |      0.726 |   0.692 |   0.758 |
| csp_lda          |        0.3 |      0.744 |   0.711 |   0.777 |
| csp_lda          |        0.2 |      0.767 |   0.73  |   0.802 |
| bandpower_logreg |        1   |      0.583 |   0.565 |   0.602 |
| bandpower_logreg |        0.8 |      0.604 |   0.584 |   0.625 |
| bandpower_logreg |        0.6 |      0.63  |   0.608 |   0.654 |
| bandpower_logreg |        0.5 |      0.643 |   0.618 |   0.668 |
| bandpower_logreg |        0.4 |      0.658 |   0.63  |   0.687 |
| bandpower_logreg |        0.3 |      0.677 |   0.646 |   0.707 |
| bandpower_logreg |        0.2 |      0.705 |   0.672 |   0.741 |


EEGNet: 0.701 on all trials, 0.802 on the most confident half, 0.839 on the most confident 30%.

## Can mean confidence flag hard participants without labels?

| method           |   spearman_conf_vs_acc |   ci_lo |   ci_hi |     p |   acc_lowest_conf_20pct |   acc_rest |   n_subjects_acc_le_55 |   auc_flag_acc_le_55 |
|:-----------------|-----------------------:|--------:|--------:|------:|------------------------:|-----------:|-----------------------:|---------------------:|
| eegnet           |                  0.39  |   0.192 |   0.555 | 0     |                   0.659 |      0.712 |                      9 |                0.469 |
| csp_lda          |                 -0.001 |  -0.206 |   0.214 | 0.996 |                   0.593 |      0.626 |                     41 |                0.422 |
| bandpower_logreg |                  0.006 |  -0.185 |   0.2   | 0.948 |                   0.551 |      0.592 |                     39 |                0.411 |


## Limits
- Confidence here is the model's own probability; no post-hoc recalibration was applied.
- Pooled coverage curves are in `results/selective_accuracy_pooled.csv`. Trial order within a session is not modelled, so abstention is evaluated offline, not in a closed loop.
- The 'hard participant' flag uses accuracy <= 55% on about 45 trials, so its group is small and the AUC is imprecise.
- Healthy volunteers, public data; nothing here shows the result transfers to patients.
