"""Temporal interference (TI) in a deliberately simple setting.

Model: infinite, homogeneous, isotropic 2D conductor (conductivity sigma = 1, arbitrary units).
Each electrode is a point current source; a stimulation 'pair' is +I at one electrode and -I at another.
Field of a point source of current I at x_s:  E(x) = I/(2*pi*sigma) * (x - x_s)/|x - x_s|^2.
Two pairs run at close frequencies f1 and f2 = f1 + df. At a point x the field is
    E(x,t) = E1(x) cos(2 pi f1 t) + E2(x) cos(2 pi f2 t).
Along a direction n the waveform has an amplitude envelope whose peak-to-peak size is
    M_n(x) = 2 * min(|E1.n|, |E2.n|)          (verified numerically in tests/test_ti.py)
and the neuron-relevant 'modulation' is taken as M(x) = max over directions n of M_n(x).
Conventional single-pair stimulation is scored by its amplitude A(x) = |E1(x)|.

NOT modelled: skull and scalp layers, boundary, real head geometry, tissue anisotropy, neuron response.
This is a teaching/analysis model, not a head model.
"""
import numpy as np

def pair_field(X, Y, src, snk, current):
    """Field of +current at src and -current at snk (each an (x, y) tuple) on grids X, Y."""
    Ex = np.zeros_like(X); Ey = np.zeros_like(X)
    for (px, py), s in ((src, +1.0), (snk, -1.0)):
        dx, dy = X - px, Y - py; r2 = dx * dx + dy * dy + 1e-12
        Ex += s * current / (2 * np.pi) * dx / r2
        Ey += s * current / (2 * np.pi) * dy / r2
    return Ex, Ey

def electrode(angle_deg, radius=1.0):
    a = np.deg2rad(angle_deg); return (radius * np.cos(a), radius * np.sin(a))

def modulation(E1, E2, n_dir=72):
    """M(x) = max_n 2*min(|E1.n|, |E2.n|); also returns the max-carrier amplitude for reference."""
    th = np.linspace(0, np.pi, n_dir, endpoint=False); M = np.zeros_like(E1[0])
    for t in th:
        c, s = np.cos(t), np.sin(t)
        M = np.maximum(M, 2 * np.minimum(np.abs(E1[0] * c + E1[1] * s), np.abs(E2[0] * c + E2[1] * s)))
    return M

def amplitude(E):
    return np.hypot(E[0], E[1])
