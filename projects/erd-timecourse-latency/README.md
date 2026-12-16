# When does the decodable signal appear? ERD time course and decision latency

**Question.** (1) At group level, how does mu desynchronisation (ERD) over the contralateral and ipsilateral motor cortex unfold after the cue? (2) How much post-cue EEG does a cross-subject decoder need, and when does its information appear?

**Status: complete.** Run 17 Dec 2026, 104 participants, 4,680 trials (EEGMMIDB runs 4/8/12, SHA-256-verified raw files). Cross-subject CSP+LDA with participant-wise 5-fold folds, EEG band-passed 8-30 Hz and downsampled to 80 Hz.

## Hypotheses (written in `analyse.py` before the first run)
- **H1** Contralateral mu ERD exceeds ipsilateral ERD, and the difference is present within the first 1-2 s.
- **H2** Cross-subject accuracy rises with the amount of post-cue EEG, is above chance with 1 s, and flattens after about 2-3 s.
- **Controls:** shuffled training labels, and a pre-cue window (-1 to 0 s) before the class is known; both must give about 50%.

A first partial run reached its best accuracy in the first 0.5 s, which H2 did not predict. I then added non-overlapping post-cue time bins and the pre-cue control to find out why, before interpreting anything; the rerun is the one reported here.

## Findings (numbers from `results/`)

**ERD time course** (median over participants, 95% bootstrap CI, 0.25 s bins). Both hemispheres desynchronise strongly: about -27% to -29% at 0.6-1.1 s, easing to about -20% by 3-4 s. The contralateral minus ipsilateral difference is small: -2.6 percentage points at 0.6 s (CI -5.8 to -0.7), -3.6 at 0.9 s (-6.9 to -0.9) and -3.3 at 3.4 s (-5.9 to -0.2); the other bins include zero (20 bins, uncorrected). So H1 is only weakly supported.

**Decoding versus amount of EEG** (mean participant accuracy, 95% CI):

| EEG used | Accuracy |
|---|---|
| first 0.5 s | 0.632 (0.612-0.651) |
| first 1 s | 0.641 (0.622-0.660) |
| first 2 s | 0.615 (0.593-0.637) |
| all 4 s | 0.613 (0.589-0.638) |
| bin 0-0.5 s / 0.5-1 s | 0.632 / 0.638 |
| bin 1-2 s / 2-3 s / 3-4 s | 0.585 / 0.554 / 0.546 |
| pre-cue control (-1 to 0 s) | 0.501 (0.490-0.511) |
| label shuffle (1 s / 4 s) | 0.502 / 0.506 |

91% of participants are above chance with 1 s of EEG, 80% with 4 s. **H2 is refuted:** accuracy is highest with the first 0.5-1 s and extra EEG does not help; the informative signal is concentrated right after the cue. The controls sit at 50%, so this is not label leakage in the pipeline.

**Reading.** For this cohort, offline and cue-locked, a cross-subject decoder reaches its best accuracy (about 64%) within a second, which matters for latency in brain-computer interfaces. Why the information is so early is not settled by these data: it could be early imagery-related desynchronisation, but also a cue-evoked or visual-attention response to the lateralised target. Separating these needs eye channels or cue-independent timing, and is the obvious next step.

## Limits
- Offline, cue-locked trials; a real interface has no cue timing. Only CSP+LDA was tested, so another decoder could use later time better.
- Median of percentage change against a mean baseline is biased downward in the baseline bins themselves (about -10% before the cue); read the curves relative to each other.
- Decoding data were downsampled to 80 Hz and epoched from -1 s, so a few trials near recording starts are dropped for the ERD curve (42-44 of 45 for nine participants).
- The 0-0.25 s bin shows a brief transient in the ERD curve (a jump towards zero around the cue) that I did not investigate; the figure's y-axis label is clipped.
- GroupKFold gives one deterministic split, not several seeds. Healthy volunteers, one public dataset.

## Reproduce
```bash
pip install -r requirements.txt
python ../eeg-gnn-fyp/scripts/download_physionet_verified.py --raw-root /data/raw --manifest /data/manifest.csv
python analyse.py --raw-root /data/raw       # about 25 minutes on 2 CPUs, about 4 GB RAM
```
Evidence: `results/summary.md`, `results/decoding_vs_window.csv`, `results/erd_time_course.csv`, `results/run_info.json`, `figures/time_course_and_latency.png`.
