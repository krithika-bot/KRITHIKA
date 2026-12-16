# Can a cross-subject EEG decoder tell when it is wrong?

**Question.** For a motor-imagery decoder that has never seen the user, is the model's own confidence informative (a) about which *trials* to trust and (b) about which *people* it fails for, without needing labels?

**Status: complete (predictions-level analysis).** Run date 16 Dec 2026. Input: held-out per-trial predictions and class probabilities of the full-cohort EEGMMIDB study in [`../eeg-gnn-fyp/results/full_cohort`](../eeg-gnn-fyp/results/full_cohort); 104 participants, participant-wise five-fold CV, three seeds.

## Findings (all numbers from `results/`)

| Finding | Number |
|---|---|
| EEGNet calibration | expected calibration error 0.036, Brier score 0.196 (CSP+LDA ECE 0.025; band-power logistic regression 0.066) |
| Trial level: keep only the most confident trials (EEGNet, mean per person) | 0.701 on all trials, 0.739 on the top 80%, 0.802 on the top 50% (95% CI 0.775–0.827), 0.839 on the top 30% |
| Same for CSP+LDA | 0.619 on all trials, 0.706 on the top 50% |
| Person level: does a person's mean confidence track their accuracy? | EEGNet Spearman 0.39 (95% CI 0.19–0.56); CSP+LDA −0.001; band-power 0.006 |
| Can mean confidence flag people with accuracy ≤ 55% (EEGNet, 9 such people)? | AUC 0.47, i.e. no better than chance |

**Reading.** Confidence is a useful filter for *which trials* to act on: accuracy rises from 70% to 80% if the decoder abstains on its least confident half. It is not a reliable way to find *which users* the decoder fails for, even though the two are weakly related for EEGNet. For assistive use this argues for per-user calibration data rather than trusting a model's self-assessment.

## Limits
- Offline evaluation; trial order is not modelled and there is no closed loop. Abstaining halves throughput.
- Confidence is the raw model probability; no recalibration was applied.
- The "hard participant" group is small (about 45 trials per person, 9 EEGNet cases), so the AUC is imprecise.
- Healthy volunteers, public data; nothing here shows transfer to patients.

## Reproduce
```bash
pip install -r requirements.txt
python analyse.py      # about 20 s; asserts that stored labels agree with stored probabilities
```
Evidence: `results/summary.md`, `results/*.csv`, `results/run_info.json`, `figures/confidence_summary.png`.
