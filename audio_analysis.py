"""Het rekenwerk: metingen uit een audiobestand halen."""
import librosa
import numpy as np
import pyloudnorm as pyln
from scipy.signal import butter, resample_poly, sosfiltfilt, welch

CLIP_LEVEL = 0.999     # vanaf hier tellen we een sample als geclipt
CLIP_MIN_RUN = 3       # pas bij zoveel opeenvolgende samples telt het als clipping
WINDOW_S = 3           # lengte van een short-term venster (seconden)
HOP_S = 1              # stap tussen vensters (seconden)
LOUD_SHARE = 0.3       # de luidste 30% van de vensters noemen we "de drops"
LOW_CUTOFF_HZ = 120    # onder deze frequentie hoort de bas mono te zijn
MIN_DURATION_S = 0.5   # pyloudnorm heeft minstens 0,4 s nodig

BANDS = {
    "sub": (20, 60),
    "bass": (60, 120),
    "low_mid": (120, 500),
    "mid": (500, 2000),
    "presence": (2000, 6000),
    "high": (6000, 20000),
}


def to_db(x):
    return float(20 * np.log10(max(x, 1e-6)))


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


def band_balance(y, mask, sr):
    """Energie per band in dB ten opzichte van het totaal. Vermogen van beide kanalen opgeteld."""
    psd = None
    for ch in y:
        x = ch[mask]
        f, p = welch(x, fs=sr, nperseg=min(8192, len(x)))
        psd = p if psd is None else psd + p
    df = f[1] - f[0]
    power = {n: float(psd[(f >= lo) & (f < hi)].sum() * df) for n, (lo, hi) in BANDS.items()}
    total = sum(power.values()) or 1e-20
    return {n: float(10 * np.log10(max(p / total, 1e-12))) for n, p in power.items()}


def analyse(path):
    # mono=False behoudt beide kanalen; sr=None behoudt de originele samplerate
    y, sr = librosa.load(path, sr=None, mono=False)
    if y.ndim == 1:
        y = y[np.newaxis, :]
    stereo = y.shape[0] > 1
    n = y.shape[1]
    if n < MIN_DURATION_S * sr:
        raise ValueError(
            f"Bestand is te kort ({n / sr:.2f} s); minimaal {MIN_DURATION_S} s nodig."
        )
    data = y.T.astype(np.float64)  # pyloudnorm wil (samples, kanalen)

    # Loudness en de luide delen ("drops")
    lufs = float(pyln.Meter(sr).integrated_loudness(data))
    if not np.isfinite(lufs):
        lufs = -70.0
    starts, values = short_term_lufs(data, sr)
    mask, lufs_drop = drop_mask(n, starts, values, sr)
    if lufs_drop is None:
        lufs_drop = lufs

    # Pieken en dynamiek
    tp = true_peak_db(y, sr)
    clip_events, clip_percent = clipping(y)

    # Metingen op de drops
    corr = correlation(y[0][mask], y[1][mask]) if stereo else 1.0
    lr_diff = level_diff_db(y[0][mask], y[1][mask]) if stereo else 0.0
    low_corr, low_lr_diff = low_stereo(y, mask, sr)
    balance = band_balance(y, mask, sr)

    # 200 pieken om de golfvorm te tekenen
    mono = y.mean(axis=0)
    chunks = np.array_split(np.abs(mono), 200)
    peaks = np.array([c.max() if len(c) else 0 for c in chunks])
    peaks = (peaks / (peaks.max() or 1)).tolist()

    return {
        "duration": float(n / sr),
        "lufs": lufs,                   # hele track
        "lufs_drop": lufs_drop,         # de luide delen
        "true_peak_db": tp,
        "plr_drop": tp - lufs_drop,
        "clip_events": clip_events,
        "clip_percent": clip_percent,
        "stereo": stereo,
        "correlation": corr,            # op de drops (None = niet te bepalen)
        "lr_diff_db": lr_diff,          # op de drops, positief = links luider
        "low_correlation": low_corr,    # onder 120 Hz (None = geen bas, mono of stil kanaal)
        "low_lr_diff_db": low_lr_diff,  # onder 120 Hz
        "balance": balance,             # dB per band, op de drops
        "peaks": peaks,
    }