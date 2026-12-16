"""Run: python -I -m unittest discover -s tests   (from the project folder). Needs numpy, scipy."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from scipy.signal import hilbert
from ti_model import pair_field, electrode, modulation

class TI(unittest.TestCase):
    def test_envelope_formula_matches_simulated_waveforms(self):
        """Peak-to-peak envelope of a1 cos(2 pi f1 t) + a2 cos(2 pi f2 t) equals 2 min(|a1|,|a2|)."""
        fs, f1, f2, T = 50000, 1000.0, 1010.0, 0.1         # exactly one beat period, so the signal is periodic
        t = np.arange(int(fs * T)) / fs
        for a1, a2 in [(1, 1), (1, .5), (.3, 1), (2, .1)]:
            env = np.abs(hilbert(a1 * np.cos(2 * np.pi * f1 * t) + a2 * np.cos(2 * np.pi * f2 * t)))
            self.assertAlmostEqual((env.max() - env.min()) / (2 * min(a1, a2)), 1.0, delta=0.02)
    def test_field_is_even_under_point_reflection_for_a_symmetric_pair(self):
        X, Y = np.meshgrid(np.linspace(-.5, .5, 11), np.linspace(-.5, .5, 11))
        Ex, Ey = pair_field(X, Y, electrode(0), electrode(180), 1.0)
        np.testing.assert_allclose(Ex, Ex[::-1, ::-1], atol=1e-9); np.testing.assert_allclose(Ey, Ey[::-1, ::-1], atol=1e-9)
    def test_no_modulation_from_a_single_pair(self):
        X, Y = np.meshgrid(np.linspace(-.5, .5, 7), np.linspace(-.5, .5, 7))
        E = pair_field(X, Y, electrode(0), electrode(180), 1.0)
        zero = (np.zeros_like(X), np.zeros_like(X))
        self.assertAlmostEqual(modulation(E, zero).max().item(), 0.0)
    def test_center_value_for_perpendicular_equal_pairs(self):
        X, Y = np.array([[0.0]]), np.array([[0.0]])
        E1 = pair_field(X, Y, electrode(0), electrode(180), 1.0); E2 = pair_field(X, Y, electrode(90), electrode(270), 1.0)
        a = np.hypot(*E1).item(); self.assertAlmostEqual(modulation(E1, E2).item() / a, np.sqrt(2), delta=0.03)
if __name__ == "__main__": unittest.main()
