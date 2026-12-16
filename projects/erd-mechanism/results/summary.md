# Brain signal vs decoder accuracy: results

Generated 2026-12-16 19:15 UTC by `analyse.py`. 104 participants, runs 4/8/12, baseline (-1.0, 0.0) s, task window (0.5, 1.5) s; mu (8, 13) Hz, beta (13, 30) Hz.

## Spearman correlation of each feature with participant accuracy (95% bootstrap CI over participants; Holm over 15 tests)

| accuracy_of      | feature            |   n |   spearman |   ci_lo |   ci_hi |     p |   p_holm |
|:-----------------|:-------------------|----:|-----------:|--------:|--------:|------:|---------:|
| eegnet           | lat_auc_mu         | 104 |      0.214 |   0.021 |   0.396 | 0.029 |    0.072 |
| eegnet           | lat_auc_beta       | 104 |      0.204 |   0.017 |   0.381 | 0.038 |    0.072 |
| eegnet           | erd_mu             | 104 |      0.284 |   0.102 |   0.445 | 0.004 |    0.03  |
| eegnet           | erd_beta           | 104 |      0.288 |   0.114 |   0.454 | 0.003 |    0.03  |
| eegnet           | rest_mu_prominence | 104 |      0.231 |   0.039 |   0.397 | 0.018 |    0.072 |
| csp_lda          | lat_auc_mu         | 104 |      0.289 |   0.11  |   0.454 | 0.003 |    0.03  |
| csp_lda          | lat_auc_beta       | 104 |      0.242 |   0.043 |   0.428 | 0.013 |    0.067 |
| csp_lda          | erd_mu             | 104 |      0.368 |   0.181 |   0.531 | 0     |    0.002 |
| csp_lda          | erd_beta           | 104 |      0.37  |   0.184 |   0.529 | 0     |    0.002 |
| csp_lda          | rest_mu_prominence | 104 |      0.374 |   0.202 |   0.529 | 0     |    0.001 |
| bandpower_logreg | lat_auc_mu         | 104 |      0.297 |   0.108 |   0.467 | 0.002 |    0.024 |
| bandpower_logreg | lat_auc_beta       | 104 |      0.229 |   0.028 |   0.396 | 0.019 |    0.072 |
| bandpower_logreg | erd_mu             | 104 |      0.288 |   0.097 |   0.453 | 0.003 |    0.03  |
| bandpower_logreg | erd_beta           | 104 |      0.285 |   0.095 |   0.464 | 0.003 |    0.03  |
| bandpower_logreg | rest_mu_prominence | 104 |      0.307 |   0.122 |   0.482 | 0.002 |    0.018 |

## Participants at or below 55% EEGNet accuracy vs the rest

| feature            |   median_hard |   median_rest |   n_hard |   mannwhitney_p |
|:-------------------|--------------:|--------------:|---------:|----------------:|
| lat_auc_mu         |         0.512 |         0.528 |        9 |           0.459 |
| lat_auc_beta       |         0.522 |         0.559 |        9 |           0.301 |
| erd_mu             |         0.019 |         0.091 |        9 |           0.089 |
| erd_beta           |        -0.006 |         0.044 |        9 |           0.024 |
| rest_mu_prominence |         0.136 |         0.19  |        9 |           0.392 |

## Feature distributions

|                    |   count |   mean |   std |    min |    25% |   50% |   75% |   max |   frac_lat_auc_gt_0.5 |
|:-------------------|--------:|-------:|------:|-------:|-------:|------:|------:|------:|----------------------:|
| lat_auc_mu         |     104 |  0.527 | 0.104 |  0.267 |  0.453 | 0.525 | 0.588 | 0.81  |                 0.596 |
| lat_auc_beta       |     104 |  0.557 | 0.099 |  0.33  |  0.499 | 0.549 | 0.615 | 0.822 |                 0.74  |
| erd_mu             |     104 |  0.085 | 0.139 | -0.134 | -0.017 | 0.079 | 0.151 | 0.51  |               nan     |
| erd_beta           |     104 |  0.04  | 0.07  | -0.082 | -0.008 | 0.035 | 0.083 | 0.264 |               nan     |
| rest_mu_prominence |     104 |  0.233 | 0.211 | -0.09  |  0.072 | 0.189 | 0.368 | 0.875 |               nan     |
