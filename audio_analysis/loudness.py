"""Volume: loudness (LUFS), de luide delen ("drops"), pieken, clipping en het verloop door de track."""
import numpy as np
import pyloudnorm as pyln
from scipy.signal import resample_poly

from .maths import to_db
from .settings import CLIP_LEVEL, CLIP_MIN_RUN, CURVE_POINTS, HOP_S, LOUD_SHARE, WINDOW_S


def short_term_lufs(data, sr):
    """LUFS per venster van 3 seconden. Geeft startposities en waarden, stille vensters vallen weg."""
    meter = pyln.Meter(sr)
    win, hop = int(WINDOW_S * sr), int(HOP_S * sr)
    if len(data) < win:
        return np.array([], dtype=int), np.array([])
    starts = np.arange(0, len(data) - win + 1, hop)
    values = np.array([meter.integrated_loudness(data[s:s + win]) for s in starts])
    ok = np.isfinite(values)
    return starts[ok], values[ok]


def drop_mask(n, starts, values, sr):
    """Bool-masker over alle samples die in de luidste vensters vallen, plus hun mediane LUFS."""
    if len(values) == 0:
        return np.ones(n, dtype=bool), None
    win = int(WINDOW_S * sr)
    k = max(1, int(len(values) * LOUD_SHARE))
    idx = np.argsort(values)[::-1][:k]
    mask = np.zeros(n, dtype=bool)
    for s in starts[idx]:
        mask[s:s + win] = True
    return mask, float(np.median(values[idx]))


def true_peak_db(y, sr, chunk_s=5):
    """Piek na 4x oversampling, in overlappende stukjes om geheugen te sparen."""
    step = int(chunk_s * sr)
    pad = 256  # extra samples aan beide kanten, na het resamplen weggeknipt
    n = y.shape[1]
    peak = 0.0
    for s in range(0, n, step):
        a, b = max(0, s - pad), min(n, s + step + pad)
        up = resample_poly(y[:, a:b], 4, 1, axis=1)
        core = up[:, (s - a) * 4:(min(s + step, n) - a) * 4]
        peak = max(peak, float(np.abs(core).max()))
    return to_db(peak)


def clipping(y):
    """Telt clip-events: reeksen van minstens CLIP_MIN_RUN opeenvolgende geclipte samples."""
    mask = np.abs(y).max(axis=0) >= CLIP_LEVEL
    padded = np.concatenate(([0], mask.astype(np.int8), [0]))
    d = np.diff(padded)
    lengths = np.flatnonzero(d == -1) - np.flatnonzero(d == 1)
    keep = lengths >= CLIP_MIN_RUN
    return int(keep.sum()), float(lengths[keep].sum() / mask.size * 100)


def loudness_range(values):
    """Verschil tussen de 10e en 95e percentiel van de short-term loudness (in LU)."""
    if len(values) < 5:
        return None
    return float(np.percentile(values, 95) - np.percentile(values, 10))


def loudness_curve(starts, values, n, sr):
    """Loudness over de tijd, op CURVE_POINTS punten. Weergegeven op een vaste schaal -30..0 LUFS."""
    if len(values) < 2:
        return [0.05] * CURVE_POINTS
    win = WINDOW_S * sr
    times = (starts + win / 2) / sr
    grid = np.linspace(0, n / sr, CURVE_POINTS)
    curve = np.interp(grid, times, values)
    return np.clip((curve + 30) / 30, 0.05, 1).tolist()
