"""Het rekenwerk: metingen uit een audiobestand halen."""
import librosa
import numpy as np


def to_db(x):
    return float(20 * np.log10(max(x, 1e-6)))


def analyse(path):
    # mono=False behoudt beide kanalen; sr=None behoudt de originele samplerate
    y, sr = librosa.load(path, sr=None, mono=False)
    if y.ndim == 1:
        y = y[np.newaxis, :]
    stereo = y.shape[0] > 1
    mono = y.mean(axis=0)

    peak = float(np.max(np.abs(y)))
    rms = float(np.sqrt(np.mean(mono**2)))
    corr = float(np.nan_to_num(np.corrcoef(y[0], y[1])[0, 1])) if stereo else 1.0

    # Verdeling van energie over laag, midden en hoog
    spec = np.abs(np.fft.rfft(mono)) ** 2
    freqs = np.fft.rfftfreq(len(mono), 1 / sr)
    total = spec.sum() or 1.0
    bands = {"low": (20, 250), "mid": (250, 4000), "high": (4000, 20000)}
    balance = {
        name: float(spec[(freqs >= lo) & (freqs < hi)].sum() / total)
        for name, (lo, hi) in bands.items()
    }

    # 200 pieken om de golfvorm in de browser te tekenen
    chunks = np.array_split(np.abs(mono), 200)
    peaks = np.array([c.max() if len(c) else 0 for c in chunks])
    peaks = (peaks / (peaks.max() or 1)).tolist()

    return {
        "duration": float(len(mono) / sr),
        "peak_db": to_db(peak),
        "rms_db": to_db(rms),
        "stereo": stereo,
        "correlation": corr,
        "balance": balance,
        "peaks": peaks,
    }