# Krithika Mala

### B.Sc. Computer Science (AI/ML) | Computational Neuroscience | Neurotechnology | Research R&D

I am a B.Sc. Computer Science student specializing in Artificial Intelligence and Machine Learning, developing a research direction at the intersection of computation, biological signals and neuroscience.

My current goal is to build rigorous computational skills for neuroscience research: Python, machine learning, data analysis, signal processing and scientific computing, while developing foundational knowledge of EEG, EMG and multimodal physiological data.

## Research interests

- Computational neuroscience
- Neural and physiological signal analysis
- Machine learning for neuroscience
- EEG / EMG and multimodal biosignals
- Brain dynamics and human-state modelling
- Non-invasive neurotechnology
- Human-centred AI and assistive technology
- Scientific computing, statistics and reproducible research

## Technical foundation

**Computer Science & AI/ML**
- Python
- Machine Learning
- Artificial Intelligence
- Data Analysis & Statistics
- R
- Object-Oriented Programming
- Data Structures & Algorithms

**Research / engineering areas being developed**
- Signal processing
- Time-series analysis
- Physiological sensor data
- Wearable sensing
- Research prototyping
- Experimental design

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

## Selected research projects

### NEURO STORE — Wearable Neuro-Muscular Monitoring Prototype
A non-invasive research prototype exploring longitudinal monitoring of neuromuscular activity and movement using wearable sensing, EMG/IMU data and personal-baseline analysis.

**Focus:** EMG • IMU • signal processing • wearable sensing • longitudinal data

> Prototype / R&D stage. Not a diagnostic or treatment device.

### Neuro-Behavior Network (NBN)
A conceptual R&D framework for computational modelling of human state from multimodal physiological and behavioural signals, with emphasis on temporal modelling, individual baselines, uncertainty and responsible decision support.

**Focus:** AI/ML • multimodal signals • human-state modelling • computational neuroscience

> Conceptual R&D stage. No experimental validation is claimed yet.

### EEG Analysis — Public Motor-Task EEG
A reproducible computational neuroscience project using the open-access PhysioNet EEG Motor Movement/Imagery Dataset through MNE-Python. The first implementation uses documented motor-execution runs to build a preprocessing → spectral-feature → subject-grouped baseline ML pipeline.

**Focus:** EEG • Python • MNE-Python • signal processing • spectral features • machine learning • reproducibility

> Results are reported in the project folder and the full-cohort report.

### EEG Graph Neural Network — Final-year project
A cross-subject EEG motor-imagery study on 104 PhysioNet participants comparing classical baselines, EEGNet and electrode-graph models. Full-cohort results are in the project folder (EEGNet 70.1% mean participant accuracy; the distance graph did not beat its identity control after Holm correction).

**Evidence:** [Full project documentation](projects/eeg-gnn-fyp/docs/PROJECT_DOCUMENTATION.md) · [Project source](projects/eeg-gnn-fyp/README.md) · [Software validation record](projects/eeg-gnn-fyp/docs/VALIDATION.md) · [Colab notebook](projects/eeg-gnn-fyp/notebooks/run_on_colab.ipynb)

> Results are specific to this public dataset and evaluation protocol. Synthetic smoke-test output is not reported as evidence.

### Neural Mass Model — Wilson–Cowan population dynamics
A deterministic implementation of the published two-population excitatory/inhibitory model, with reproducible parameter sweeps, timestep sensitivity evidence, generated CSVs, and vector figures.

**Evidence:** [Complete project documentation](projects/neural-mass-model/PROJECT_DOCUMENTATION.md) · [Methods](projects/neural-mass-model/docs/METHODS.md) · [Results](projects/neural-mass-model/docs/RESULTS.md) · [Reproduction code](projects/neural-mass-model/scripts/run_analysis.py)

> Software simulation only. No EEG, human, animal, or clinical data were used, and no biological validity is claimed.

## Reproducible computational demonstrations

These small projects are deliberately reproducible and use synthetic data. They demonstrate the computational foundation behind my transition from AI/ML toward neuroscience research.

- [Signal Processing Basics](projects/signal-processing-basics/README.md) — filtering and feature extraction from a synthetic time-series.
- [EMG Feature Demonstration](projects/emg-feature-demo/README.md) — common time-domain features from a synthetic EMG-like signal.
- [Time-Series ML Demonstration](projects/time-series-ml-demo/README.md) — feature engineering, classification and evaluation on synthetic data.
- [EEG Analysis](projects/eeg-analysis/README.md) — real public EEG dataset workflow with subject-grouped baseline evaluation.

> Synthetic demonstrations are educational software projects, not human-subject experiments and not clinical models.

## Research documentation

- [Research Portfolio](research/README.md)
- [Research Status](research/RESEARCH_STATUS.md)
- [NEURO STORE](projects/NEURO_STORE.md)
- [NBN](projects/NBN.md)
- [NBN Research Manuscript Draft v1](research/NBN_Research_Manuscript_Draft_v1.md)
- [EEG Analysis Research Report](projects/eeg-analysis/research_report.md)
- [EEG-GNN Software Validation Record](projects/eeg-gnn-fyp/docs/VALIDATION.md)

## Academic direction

I am building a transition from Computer Science / AI/ML toward neuroscience research, with particular interest in computational analysis of neural signals, brain dynamics and non-invasive neurotechnology.

## Research philosophy

> Build carefully. Measure honestly. Learn across disciplines. Turn computational ideas into experimentally testable research.

## Academic & professional links

- **GitHub:** https://github.com/krithika-bot
- **Email:kruthikamala23@gmail.
- **Personal research portfolio:** [Add portfolio URL when available]

> Keep only links that are active and professional. Do not publish a personal phone number or other sensitive information on the public GitHub profile unless you specifically want it public.

## Current status

This is a research-oriented student portfolio. Concepts, prototypes, experiments and manuscript drafts are explicitly distinguished; unpublished ideas are not presented as established results.
