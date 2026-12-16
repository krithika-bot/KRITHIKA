"""Run: python -m unittest discover -s tests   (from the project folder)"""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from sleep_staging import band_features, FS, BANDS

class Feat(unittest.TestCase):
    def test_pure_tone_lands_in_the_right_band(self):
        t = np.arange(int(30 * FS)) / FS; names = list(BANDS)
        for f0, band in [(2, "delta"), (6, "theta"), (10, "alpha"), (14, "sigma"), (22, "beta")]:
            v = band_features(np.vstack([np.sin(2 * np.pi * f0 * t)] * 2)); k = names.index(band)
            rel = v[2 * len(names) * 0 + np.arange(len(names)) * 4 + 2]       # relative power of channel 0 for each band
            self.assertEqual(int(np.argmax(rel)), k, (f0, band))
    def test_feature_length(self):
        self.assertEqual(band_features(np.random.default_rng(0).normal(size=(2, int(30 * FS)))).shape, (2 * (2 * len(BANDS)) + 2,))
if __name__ == "__main__": unittest.main()
