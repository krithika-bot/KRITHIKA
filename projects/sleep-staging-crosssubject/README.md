# Cross-subject sleep staging: how big is the drop when the model has never seen the person?

**Question.** On Sleep-EDF Expanded (PhysioNet, sleep-cassette), how much accuracy is lost when a staging model is tested on unseen participants, compared with a random split of epochs that lets the same person appear in training and test?

**Status: code complete and unit-tested; NOT YET RUN ON REAL DATA.** The session that built it could not reach physionet.org. No result is claimed. The pipeline was exercised on random synthetic data only to confirm that the code path runs; those outputs were deleted because they carry no scientific meaning.

## Design
- Data: first N subjects of the sleep-cassette recordings via `mne.datasets.sleep_physionet` (channels EEG Fpz-Cz and Pz-Oz, 100 Hz, 30 s epochs; stages W, N1, N2, N3 (N3 merges stages 3 and 4), REM; long wake at the start and end trimmed).
- Features: log and relative power in delta, theta, alpha, sigma and beta bands plus total power, per channel (Welch).
- Models: standardised logistic regression and a random forest, class-weighted.
- Schemes: participant-wise 5-fold (GroupKFold), random-epoch 5-fold (leaky), and a participant-wise label-shuffle canary that should fall near chance.
- Metrics: accuracy, macro-F1, Cohen's kappa, per-person macro-F1 and kappa.

## Run
```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v     # feature tests
python sleep_staging.py --subjects 20       # needs physionet.org; writes results/sleep_edf_20_subjects/
```
Report the numbers only from `results/sleep_edf_*`, with the recording list in `recordings.csv`.

## Limits to state when reporting
Sleep staging is not the same as predicting sleep onset (the topic of Li et al., Nature Neuroscience 2025). Healthy-age subset only; band-power features and classical models are a baseline, not a state-of-the-art model.
