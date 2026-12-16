# Brain signal vs decoder accuracy: results

Generated 2026-12-16 18:31 UTC by `analyse.py`. 104 participants, runs 4/8/12, baseline (-1.0, 0.0) s, task window (0.5, 4.0) s; mu (8, 13) Hz, beta (13, 30) Hz.

## Spearman correlation of each feature with participant accuracy (95% bootstrap CI over participants; Holm over 15 tests)

| accuracy_of      | feature            |   n |   spearman |   ci_lo |   ci_hi |     p |   p_holm |
|:-----------------|:-------------------|----:|-----------:|--------:|--------:|------:|---------:|
| eegnet           | lat_auc_mu         | 104 |      0.212 |   0.018 |   0.395 | 0.031 |    0.083 |
| eegnet           | lat_auc_beta       | 104 |      0.197 |   0.01  |   0.373 | 0.045 |    0.083 |
| eegnet           | erd_mu             | 104 |      0.284 |   0.103 |   0.445 | 0.003 |    0.028 |
| eegnet           | erd_beta           | 104 |      0.289 |   0.115 |   0.452 | 0.003 |    0.028 |
| eegnet           | rest_mu_prominence | 104 |      0.231 |   0.038 |   0.397 | 0.018 |    0.083 |
| csp_lda          | lat_auc_mu         | 104 |      0.291 |   0.111 |   0.454 | 0.003 |    0.028 |
| csp_lda          | lat_auc_beta       | 104 |      0.235 |   0.038 |   0.42  | 0.017 |    0.083 |
| csp_lda          | erd_mu             | 104 |      0.368 |   0.178 |   0.527 | 0     |    0.002 |
| csp_lda          | erd_beta           | 104 |      0.37  |   0.184 |   0.529 | 0     |    0.002 |
| csp_lda          | rest_mu_prominence | 104 |      0.374 |   0.2   |   0.529 | 0     |    0.001 |
| bandpower_logreg | lat_auc_mu         | 104 |      0.299 |   0.11  |   0.468 | 0.002 |    0.022 |
| bandpower_logreg | lat_auc_beta       | 104 |      0.226 |   0.029 |   0.392 | 0.021 |    0.083 |
| bandpower_logreg | erd_mu             | 104 |      0.287 |   0.099 |   0.451 | 0.003 |    0.028 |
| bandpower_logreg | erd_beta           | 104 |      0.286 |   0.094 |   0.462 | 0.003 |    0.028 |
| bandpower_logreg | rest_mu_prominence | 104 |      0.308 |   0.123 |   0.483 | 0.001 |    0.017 |

## Participants at or below 55% EEGNet accuracy vs the rest

| feature            |   median_hard |   median_rest |   n_hard |   mannwhitney_p |
|:-------------------|--------------:|--------------:|---------:|----------------:|
| lat_auc_mu         |         0.512 |         0.52  |        9 |           0.495 |
| lat_auc_beta       |         0.522 |         0.561 |        9 |           0.295 |
| erd_mu             |         0.019 |         0.085 |        9 |           0.089 |
| erd_beta           |        -0.006 |         0.044 |        9 |           0.023 |
| rest_mu_prominence |         0.136 |         0.19  |        9 |           0.386 |

## Feature distributions

|                    |   count |   mean |   std |    min |    25% |   50% |   75% |   max |   frac_lat_auc_gt_0.5 |
|:-------------------|--------:|-------:|------:|-------:|-------:|------:|------:|------:|----------------------:|
| lat_auc_mu         |     104 |  0.527 | 0.103 |  0.267 |  0.458 | 0.52  | 0.588 | 0.81  |                 0.596 |
| lat_auc_beta       |     104 |  0.557 | 0.099 |  0.33  |  0.495 | 0.552 | 0.614 | 0.822 |                 0.731 |
| erd_mu             |     104 |  0.085 | 0.141 | -0.134 | -0.018 | 0.078 | 0.151 | 0.51  |               nan     |
| erd_beta           |     104 |  0.04  | 0.07  | -0.082 | -0.008 | 0.037 | 0.081 | 0.264 |               nan     |
| rest_mu_prominence |     104 |  0.234 | 0.211 | -0.09  |  0.072 | 0.189 | 0.368 | 0.875 |               nan     |
