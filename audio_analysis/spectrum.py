"""Frequenties: balans per band, gemiddeld spectrum en het spectrogram."""
import base64

import librosa
import numpy as np
from scipy.signal import welch

from .settings import ANALYSIS_SR, BANDS, N_BINS, TIME_FRAMES


def mask_psd(y, mask, sr):
    """Vermogensspectrum van de gemaskeerde delen; vermogen van beide kanalen opgeteld."""
    psd = None
    for ch in y:
        x = ch[mask]
        f, p = welch(x, fs=sr, nperseg=min(8192, len(x)))
        psd = p if psd is None else psd + p
    return f, psd


def band_balance(f, psd):
    """Energie per band in dB ten opzichte van het totaal."""
    df = f[1] - f[0]
    power = {n: float(psd[(f >= lo) & (f < hi)].sum() * df) for n, (lo, hi) in BANDS.items()}
    total = sum(power.values()) or 1e-20
    return {n: float(10 * np.log10(max(p / total, 1e-12))) for n, p in power.items()}


def avg_spectrum(f, psd, points=64):
    """Gemiddeld spectrum op log-frequentie-as, in dB relatief aan de hoogste punt."""
    edges = np.geomspace(20, 20000, points + 1)
    centers = np.sqrt(edges[:-1] * edges[1:])
    power = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (f >= lo) & (f < hi)
        power.append(psd[sel].mean() if sel.any() else np.nan)
    power = np.array(power)
    # gaten (te weinig resolutie in de laagste banden) opvullen door te interpoleren
    ok = np.isfinite(power)
    power = np.interp(np.arange(points), np.flatnonzero(ok), power[ok])
    db = 10 * np.log10(np.maximum(power / power.max(), 1e-12))
    return {"freqs": centers.round(1).tolist(), "db": np.clip(db, -90, 0).round(1).tolist()}


def spectro_data(mono):
    """Spectrogram op een logaritmische frequentie-as plus energie per gebied over de tijd.

    Log-schaal (en geen mel) omdat bij house en garage alles in de lage frequenties gebeurt.
    """
    n_fft = 4096                                   # 5 Hz resolutie: genoeg om kick en sub te scheiden
    hop = 512
    while len(mono) / hop > 3200 and hop < n_fft // 2:   # lange tracks: grotere stap, anders te veel geheugen
        hop *= 2
    power = np.abs(librosa.stft(mono, n_fft=n_fft, hop_length=hop)) ** 2     # (frequentie, tijd)
    f = librosa.fft_frequencies(sr=ANALYSIS_SR, n_fft=n_fft)

    # Tijd terugbrengen tot TIME_FRAMES kolommen (gemiddeld vermogen per kolom)
    n_cols = min(TIME_FRAMES, power.shape[1])
    starts = np.linspace(0, power.shape[1], n_cols, endpoint=False).astype(int)
    counts = np.diff(np.append(starts, power.shape[1]))
    pooled = np.add.reduceat(power, starts, axis=1) / counts

    # Energie per gebied: echte vermogenssom over de FFT-bins
    groups = {"low": (f >= 20) & (f < 120), "mid": (f >= 120) & (f < 2000), "high": f >= 2000}
    sums = {k: pooled[m].sum(axis=0) for k, m in groups.items()}
    top = max(v.max() for v in sums.values()) or 1e-20
    bands = {k: np.clip(10 * np.log10(np.maximum(v / top, 1e-9)), -60, 0).round(1).tolist() for k, v in sums.items()}

    # Log-frequentie-as: gemiddeld over de FFT-bins in elke rij, of interpoleren waar de FFT te grof is
    centers = np.geomspace(30, 11000, N_BINS)
    half = (centers[1] / centers[0]) ** 0.5
    df = f[1]
    rows = np.empty((N_BINS, n_cols))
    for i, c in enumerate(centers):
        lo, hi = int(np.ceil(c / half / df)), int(np.floor(c * half / df))
        if hi >= lo:
            rows[i] = pooled[lo:hi + 1].mean(axis=0)
        else:
            x = c / df
            i0 = int(x)
            w = x - i0
            rows[i] = pooled[i0] * (1 - w) + pooled[i0 + 1] * w

    ref = np.percentile(rows, 99.5) or 1e-20       # niet de allerhoogste piek, anders wordt alles te donker
    db = 10 * np.log10(np.maximum(rows / ref, 1e-12))
    image = np.clip((db + 70) / 70 * 255, 0, 255).astype(np.uint8)
    return {
        "image_b64": base64.b64encode(image.tobytes()).decode("ascii"),   # rij-voor-rij, laagste frequentie eerst
        "bins": N_BINS,
        "frames": int(n_cols),
        "freqs": centers.round(0).astype(int).tolist(),
    }, bands
