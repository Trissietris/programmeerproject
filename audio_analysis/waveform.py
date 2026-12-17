"""De golfvorm voor de grafiek op de resultatenpagina."""
import numpy as np

from .settings import WAVE_POINTS


def waveform(y, n):
    """
    Per stukje de hoogste piek (over beide kanalen) en de RMS ("body" van het geluid), beide 0 tot 1.

    y heeft vorm (kanalen, samples), n is het aantal samples. Geeft (peaks, wave_rms) als lijsten.
    """
    idx = np.linspace(0, n, WAVE_POINTS, endpoint=False).astype(int)
    counts = np.diff(np.append(idx, n))
    peak = np.maximum.reduceat(np.abs(y).max(axis=0), idx)
    rms = np.sqrt(np.add.reduceat((y ** 2).mean(axis=0), idx) / counts)
    top = float(peak.max()) or 1.0
    return (peak / top).round(3).tolist(), (rms / top).round(3).tolist()
