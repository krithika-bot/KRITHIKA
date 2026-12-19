# Krithika K

**Computational neuroscience portfolio: EEG decoding, individual differences, and what makes brain-signal decoders fail.**
B.Sc. Computer Science (AI & ML), VISTAS, Chennai (expected May 2027). Applying for postgraduate research training in neuroscience and neurotechnology.

[Portfolio site](https://krithika-bot.github.io/KRITHIKA/) · [Technical report (PDF)](docs/assets/Technical_Report_EEG_Decoder_Failure.pdf) · [Research proposal (PDF)](docs/assets/Research_Proposal_Stroke_Neurotechnology.pdf) · [CV (PDF)](docs/assets/Krithika_K_Academic_CV.pdf) · [Research status](research/RESEARCH_STATUS.md) · [How to reproduce](REPRODUCE.md) · krithikamala23@gmail.com

All results here come from saved output files in each project's `results/` folder. Each project states its hypotheses, its limits, and what it does **not** show. Public, healthy-volunteer data only; nothing is clinical evidence. Null and modest results are reported as such.

## Start here

**Research question that connects this work:** *When a brain-signal decoder is trained on other people, how well does it work for a new person, why does it fail for some, and can it tell when it is wrong?*

| # | Project | Type | Key result (numbers from saved outputs) |
|---|---|---|---|
| 1 | [EEG graph neural network comparison](projects/eeg-gnn-fyp/README.md) | Empirical, 104 participants | EEGNet 70.1% (95% CI 67.9-72.4%); distance-graph GCN not better than its identity control (Holm p = 0.053) |
| 2 | [Individual differences in decoding](projects/subject-variability/README.md) | Empirical, stored predictions | EEGNet 10th-90th percentile 56-87%; methods fail for overlapping people (Spearman 0.65); 5 people at or below 55% under every method |
| 3 | [Why does the decoder fail for some people? (raw EEG)](projects/erd-mechanism/README.md) | Empirical, raw EEG, hypotheses stated first | All 15 correlations positive (0.20-0.37); EEGNet vs mu/beta desynchronisation strength 0.28-0.29, Holm p = 0.030; depends on the time window |
| 4 | [When does the decodable signal appear?](projects/erd-timecourse-latency/README.md) | Empirical, raw EEG, controls at 50% | Accuracy peaks with the first 1 s of EEG (64.1%) and is 61.3% with all 4 s; expectation that more EEG helps was refuted |
| 5 | [Can the decoder tell when it is wrong?](projects/decoder-confidence/README.md) | Empirical, stored predictions | Top-50% confident trials: 80.2% vs 70.1%; mean confidence does not find hard people (AUC 0.47) |
| 6 | [Temporal interference in a point-source model](projects/ti-field-model/README.md) | Simulation, 4 tests | Centre/surface 0.89 vs 0.28 for one pair; four lobes, not one deep focus; no anatomy |
| 7 | [Cross-subject sleep staging](projects/sleep-staging-crosssubject/README.md) | Code and tests only | **Not yet run on real data; no result claimed** |

Each folder has its own README, a `results/` folder with `run_info.json` (software versions and input hashes), and the script that regenerates it. Healthy-volunteer public data only; nothing here is clinical evidence.

## Evidence standards used in every project

- **Participant-wise evaluation.** Train and test people never overlap; confidence intervals are bootstrapped over participants.
- **Pre-stated hypotheses and controls.** Written in the script before the first run; label-shuffle and pre-cue controls where relevant.
- **Multiple-comparison correction.** Holm adjustment is reported; uncorrected values are labelled.
- **Provenance.** `run_info.json` stores software versions and SHA-256 hashes of inputs; 312 EDF files were checksum-verified.
- **Errors are documented.** The [ERD mechanism README](projects/erd-mechanism/README.md) contains a correction note for an analysis-window mis-statement found and fixed during review.
- **Tests and CI.** Unit tests for the simulation and feature code run on every push (see `.github/workflows/`).

## Repository layout

```
projects/        one folder per study (README, code, results, figures)
research/        status log and earlier concept notes
docs/            portfolio website (GitHub Pages), CV and technical report
report/          script that builds the technical report from the saved results
REPRODUCE.md     environment and commands
```

## Earlier work and concept notes (not evidence)

Smaller demonstrations ([signal processing](projects/signal-processing-basics/README.md), [EMG features](projects/emg-feature-demo/README.md), [time-series ML](projects/time-series-ml-demo/README.md), [EEG baseline](projects/eeg-analysis/README.md)) use synthetic or public data to show the computational foundation. The [Wilson-Cowan neural mass model](projects/neural-mass-model/README.md) is a software simulation only. Two early concept notes, [NEURO STORE](projects/NEURO_STORE.md) and [NBN](projects/NBN.md), describe ideas with **no experimental validation** and are kept only for history.

## Contact

krithikamala23@gmail.com · [Portfolio](https://krithika-bot.github.io/KRITHIKA/) · [CV](docs/assets/Krithika_K_Academic_CV.pdf)

> Build carefully. Measure honestly. Learn across disciplines.
