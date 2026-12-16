"""Stereobeeld: correlatie, breedte, mono-compatibiliteit, de bas in mono en de vectorscoop."""
import numpy as np
from scipy.signal import butter, resample_poly, sosfiltfilt

from .maths import to_db
from .settings import LOW_CUTOFF_HZ, SCOPE_POINTS


def correlation(a, b):
    """Correlatie L/R. None als die niet te bepalen is (bijv. een stil kanaal)."""
    if a.std() < 1e-9 or b.std() < 1e-9:
        return 1.0 if np.allclose(a, b, rtol=0, atol=1e-6) else None
    return float(np.corrcoef(a, b)[0, 1])


def level_diff_db(a, b):
    """RMS-verschil in dB. Positief = links luider, negatief = rechts luider."""
    return to_db(np.sqrt(np.mean(a**2))) - to_db(np.sqrt(np.mean(b**2)))


def low_stereo(y, mask, sr):
    """(correlatie, L/R-verschil) onder LOW_CUTOFF_HZ. (None, None) bij mono of geen bas."""
    if y.shape[0] < 2:
        return None, None
    down = max(1, int(sr // 1000))          # eerst naar ~1 kHz: snel en zuinig met geheugen
    fs = sr / down
    sos = butter(4, LOW_CUTOFF_HZ, btype="low", fs=fs, output="sos")
    lo = [sosfiltfilt(sos, resample_poly(ch, 1, down)) for ch in y[:2]]
    m = mask[::down][:len(lo[0])]
    a, b = lo[0][m], lo[1][m]
    if len(a) == 0 or np.sqrt(np.mean(a**2) + np.mean(b**2)) < 1e-4:   # praktisch geen bas
        return None, None
    return correlation(a, b), level_diff_db(a, b)


def stereo_extras(y, mask):
    """(breedte in dB, mono-verlies in dB), gemeten op de drops.

    Breedte = zijsignaal t.o.v. middensignaal (hoger = breder).
    Mono-verlies = hoeveel volume je verliest als je L en R optelt (0 = niets, -3 = onafhankelijk, lager = fase-uitdoving).
    """
    l, r = y[0][mask], y[1][mask]
    mid, side = (l + r) / 2, (l - r) / 2
    width = to_db(np.sqrt(np.mean(side**2))) - to_db(np.sqrt(np.mean(mid**2)))
    summed = np.mean((l + r) ** 2)
    separate = 2 * (np.mean(l**2) + np.mean(r**2))
    loss = float(10 * np.log10(max(summed, 1e-12) / max(separate, 1e-12)))
    return float(width), loss


def vectorscope(y, mask):
    """Punten voor een stereo-vectorscoop: (zij, midden), genormaliseerd naar het grootste punt. None bij mono."""
    if y.shape[0] < 2:
        return None
    l, r = y[0][mask], y[1][mask]
    if len(l) == 0:
        return None
    idx = np.random.default_rng(0).choice(len(l), size=min(SCOPE_POINTS, len(l)), replace=False)
    side, mid = (l[idx] - r[idx]) / np.sqrt(2), (l[idx] + r[idx]) / np.sqrt(2)
    scale = max(np.abs(side).max(), np.abs(mid).max(), 1e-9)
    return np.stack([side / scale, mid / scale], axis=1).round(3).tolist()
