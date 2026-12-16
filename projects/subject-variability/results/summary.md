# Individual differences in cross-subject decoding: results

Generated 2026-12-16 06:13 UTC by `analyse.py` from the held-out predictions of the full-cohort EEGMMIDB study (104 participants, participant-wise 5-fold CV, seeds 0-2).

## Integrity check
Recomputed per-participant mean accuracy matches `summary.csv` for every method (see `results/integrity_check.csv`).

## Spread across people

| method           |   mean |   ci_lo |   ci_hi |   median |   p10 |   p90 |   n_at_or_below_55 |   n_at_or_above_80 |   n_sig_above_chance_min |   n_sig_above_chance_max |   trials_per_subject |   top_quartile_share_of_correct |
|:-----------------|-------:|--------:|--------:|---------:|------:|------:|-------------------:|-------------------:|-------------------------:|-------------------------:|---------------------:|--------------------------------:|
| eegnet           |  0.701 |   0.679 |   0.724 |    0.704 | 0.563 | 0.867 |                  9 |                 21 |                       67 |                       71 |                   45 |                           0.307 |
| csp_lda          |  0.619 |   0.595 |   0.644 |    0.578 | 0.489 | 0.83  |                 41 |                 14 |                       37 |                       44 |                   45 |                           0.327 |
| bandpower_logreg |  0.583 |   0.566 |   0.602 |    0.574 | 0.489 | 0.699 |                 39 |                  2 |                       26 |                       28 |                   45 |                           0.302 |
| gcn_identity     |  0.581 |   0.566 |   0.597 |    0.567 | 0.489 | 0.679 |                 41 |                  1 |                       22 |                       24 |                   45 |                           0.297 |
| gcn_distance     |  0.569 |   0.554 |   0.585 |    0.556 | 0.474 | 0.667 |                 49 |                  2 |                       22 |                       24 |                   45 |                           0.298 |


EEGNet: mean 0.701 (95% CI 0.679-0.724), 10th to 90th percentile 0.563-0.867. 9 of 104 participants are at or below 55%; 21 are at or above 80%. With about 45 trials per person, a one-sided binomial test at 0.05 flags 67-71 participants (range over seeds) as above chance.

## Do the same people fail under different methods?

| a       | b                |   spearman |   ci_lo |   ci_hi |   p |
|:--------|:-----------------|-----------:|--------:|--------:|----:|
| eegnet  | csp_lda          |      0.648 |   0.502 |   0.759 |   0 |
| eegnet  | bandpower_logreg |      0.417 |   0.244 |   0.583 |   0 |
| eegnet  | gcn_identity     |      0.566 |   0.408 |   0.693 |   0 |
| csp_lda | bandpower_logreg |      0.589 |   0.434 |   0.712 |   0 |


## How stable is a person's accuracy across training-set resamplings (seeds)?

| method           |   mean_between_seed_spearman |   spearman_brown_3_seeds |
|:-----------------|-----------------------------:|-------------------------:|
| eegnet           |                        0.789 |                    0.918 |
| csp_lda          |                        0.899 |                    0.964 |
| bandpower_logreg |                        0.77  |                    0.91  |
| gcn_identity     |                        0.662 |                    0.855 |
| gcn_distance     |                        0.59  |                    0.812 |


## Participants at or below 55% under all of EEGNet, CSP+LDA and band-power: 5

Participants at or above 70% under all three: 8. IDs of the hard group are in `results/hard_subjects.csv`.

## Limits
- About 45 trials per person, so single-person accuracies are noisy; conclusions rest on group patterns.
- Only predictions were analysed. Why a person is hard (signal quality, mu/beta reactivity, strategy) needs the raw EEG; see the follow-up in `../erd-mechanism`.
- Seeds differ in the training sets, not in the test trials, so seed agreement measures training-set sensitivity, not test-retest reliability of the person.
