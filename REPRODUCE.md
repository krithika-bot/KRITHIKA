# Reproducing the results

Python 3.11+. Each project has its own `requirements.txt` and a script that regenerates its `results/` folder.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r projects/<project>/requirements.txt
```

## Data

The EEG studies use the public **PhysioNet EEG Motor Movement/Imagery Dataset** (104 participants used; 312 EDF files). Download from https://physionet.org/content/eegmmidb/1.0.0/ . `projects/eeg-analysis/results/full_cohort/provenance/dataset_audit.json` lists the SHA-256 checksums that were verified. Raw data are not stored in this repository.

## Commands (run from the project folder)

| Project | Command | Needs raw EEG? |
|---|---|---|
| subject-variability | `python analyse.py` | No (uses stored predictions) |
| decoder-confidence | `python analyse.py` | No (uses stored predictions) |
| erd-mechanism | `python analyse.py && python sensitivity.py` | Yes (about 15 min, 4 GB RAM) |
| erd-timecourse-latency | `python analyse.py` | Yes (about 15-25 min, 4 GB RAM) |
| ti-field-model | `python run_sweep.py && python -m pytest` | No |
| sleep-staging-crosssubject | `python -m pytest` (code only; not run on real data) | n/a |
| eeg-gnn-fyp | see its README (PyTorch; Colab notebook provided) | Yes |

Each run writes `results/run_info.json` (versions, input hashes). Re-running the stored-prediction analyses reproduces the committed numbers; only the "Generated" timestamp changes. `subject-variability` and `decoder-confidence` assert agreement with stored predictions and fail if it breaks.
