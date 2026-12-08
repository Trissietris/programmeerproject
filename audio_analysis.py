"""Het rekenwerk: metingen uit een audiobestand halen."""
import librosa
import numpy as np
import pyloudnorm as pyln
from scipy.signal import resample_poly

CLIP_LEVEL = 0.999   # vanaf hier tellen we een sample als geclipt
WINDOW_S = 3         # lengte van een short-term venster (seconden)
HOP_S = 1            # stap tussen vensters (seconden)
LOUD_SHARE = 0.3     # de luidste 30% van de vensters noemen we "de drops"


def to_db(x):
    return float(20 * np.log10(max(x, 1e-6)))


def short_term_lufs(data, sr):
    """LUFS per venster van 3 seconden. Stille vensters worden weggelaten."""
    meter = pyln.Meter(sr)
    win, hop = int(WINDOW_S * sr), int(HOP_S * sr)
    if len(data) < win:
        return np.array([])
    values = [
        meter.integrated_loudness(data[s:s + win])
        for s in range(0, len(data) - win + 1, hop)
    ]
    values = np.array(values)
    return values[np.isfinite(values)]


def true_peak_db(y, sr, chunk_s=5):
    """Piek na 4x oversampling, in stukjes om geheugen te sparen."""
    step = int(chunk_s * sr)
    peak = 0.0
    for s in range(0, y.shape[1], step):
        up = resample_poly(y[:, s:s + step], 4, 1, axis=1)
        peak = max(peak, float(np.abs(up).max()))
    return to_db(peak)


def clipping(y):
    """Aantal keer dat het signaal tegen de limiet aan zit (events) en het aandeel samples."""
    clipped = np.abs(y).max(axis=0) >= CLIP_LEVEL
    events = int(np.count_nonzero(np.diff(clipped.astype(np.int8)) == 1)) + int(clipped[0])
    return events, float(clipped.mean() * 100)


def analyse(path):
    # mono=False behoudt beide kanalen; sr=None behoudt de originele samplerate
    y, sr = librosa.load(path, sr=None, mono=False)
    if y.ndim == 1:
        y = y[np.newaxis, :]
    stereo = y.shape[0] > 1
    mono = y.mean(axis=0)
    data = y.T.astype(np.float64)  # pyloudnorm wil (samples, kanalen)

    # Loudness
    meter = pyln.Meter(sr)
    lufs = float(meter.integrated_loudness(data))
    if not np.isfinite(lufs):
        lufs = -70.0
    st = short_term_lufs(data, sr)
    if len(st):
        loudest = np.sort(st)[::-1][:max(1, int(len(st) * LOUD_SHARE))]
        lufs_drop = float(np.median(loudest))
    else:
        lufs_drop = lufs

    # Pieken en dynamiek
    tp = true_peak_db(y, sr)
    clip_events, clip_percent = clipping(y)

    # Stereo
    corr = float(np.nan_to_num(np.corrcoef(y[0], y[1])[0, 1])) if stereo else 1.0

    # Frequentiebalans (wordt in stap 3 vervangen door smallere banden)
    spec = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / sr)
    total = spec.sum() or 1.0
    bands = {"low": (20, 250), "mid": (250, 4000), "high": (4000, 20000)}
    balance = {
        name: float(spec[(freqs >= lo) & (freqs < hi)].sum() / total)
        for name, (lo, hi) in bands.items()
    }

    # 200 pieken om de golfvorm te tekenen
    chunks = np.array_split(np.abs(mono), 200)
    peaks = np.array([c.max() if len(c) else 0 for c in chunks])
    peaks = (peaks / (peaks.max() or 1)).tolist()

    return {
        "duration": float(len(mono) / sr),
        "lufs": lufs,                   # hele track
        "lufs_drop": lufs_drop,         # de luidste delen
        "true_peak_db": tp,
        "plr": tp - lufs_drop,          # dynamiek van de luide delen
        "clip_events": clip_events,
        "clip_percent": clip_percent,
        "stereo": stereo,
        "correlation": corr,
        "balance": balance,
        "peaks": peaks,
    }