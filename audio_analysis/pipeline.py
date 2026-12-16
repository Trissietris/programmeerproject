"""De dirigent: laadt een bestand en roept de metingen uit de andere bestanden in de juiste volgorde aan."""
import librosa
import numpy as np
import pyloudnorm as pyln

from .loudness import (clipping, drop_mask, loudness_curve, loudness_range, short_term_lufs, true_peak_db)
from .music import brightness_hz, key_estimate, onset_count, silence_edges, tempo_bpm
from .settings import ANALYSIS_SR, MAX_ANALYSIS_S, MIN_DURATION_S, WINDOW_S
from .spectrum import avg_spectrum, band_balance, mask_psd, spectro_data
from .stereo import correlation, level_diff_db, low_stereo, stereo_extras, vectorscope
from .waveform import waveform


def load_audio(path):
    """Laad een bestand met beide kanalen op de originele samplerate.

    Geeft (y, sr, total_s). y heeft vorm (kanalen, samples). total_s is de echte lengte van het bestand
    (None als die niet te bepalen is); langer dan MAX_ANALYSIS_S laden we niet.
    """
    try:
        total_s = librosa.get_duration(path=path)
    except Exception:
        total_s = None
    # mono=False behoudt beide kanalen; sr=None behoudt de originele samplerate
    y, sr = librosa.load(path, sr=None, mono=False, duration=MAX_ANALYSIS_S)
    if y.ndim == 1:
        y = y[np.newaxis, :]
    if y.shape[1] < MIN_DURATION_S * sr:
        raise ValueError(
            f"Bestand is te kort ({y.shape[1] / sr:.2f} s); minimaal {MIN_DURATION_S} s nodig."
        )
    return y, sr, total_s


def analyse(path, light=False):
    """Analyseer een audiobestand.

    light=True doet alleen wat nodig is voor referentietracks (frequentiebalans, tempo, loudness, dynamiek,
    loudness range en stereobreedte) en is een stuk sneller. De rest van de sleutels ontbreekt dan in het resultaat.
    """
    y, sr, total_s = load_audio(path)
    stereo = y.shape[0] > 1
    n = y.shape[1]
    data = y.T.astype(np.float64)  # pyloudnorm wil (samples, kanalen)

    # Loudness en de luide delen ("drops")
    lufs = float(pyln.Meter(sr).integrated_loudness(data))
    if not np.isfinite(lufs):
        lufs = -70.0
    starts, values = short_term_lufs(data, sr)
    mask, lufs_drop = drop_mask(n, starts, values, sr)
    if lufs_drop is None:
        lufs_drop = lufs

    if light:
        f, psd = mask_psd(y, mask, sr)
        mono22 = librosa.resample(y.mean(axis=0), orig_sr=sr, target_sr=ANALYSIS_SR)
        width = stereo_extras(y, mask)[0] if stereo else None
        return {
            "balance": band_balance(f, psd),
            "bpm": tempo_bpm(mono22),
            "lufs": lufs,
            "plr_drop": true_peak_db(y, sr) - lufs_drop,
            "lra": loudness_range(values),
            "width_db": width,
        }

    # Pieken en dynamiek
    tp = true_peak_db(y, sr)
    clip_events, clip_percent = clipping(y)

    # Metingen op de drops
    corr = correlation(y[0][mask], y[1][mask]) if stereo else 1.0
    lr_diff = level_diff_db(y[0][mask], y[1][mask]) if stereo else 0.0
    low_corr, low_lr_diff = low_stereo(y, mask, sr)
    f, psd = mask_psd(y, mask, sr)
    balance = band_balance(f, psd)
    spectrum = avg_spectrum(f, psd)
    width, mono_loss = stereo_extras(y, mask) if stereo else (None, 0.0)
    lra = loudness_range(values)
    curve = loudness_curve(starts, values, n, sr)

    # Alles met librosa op een lagere samplerate: sneller en voor deze metingen ruim voldoende
    mono22 = librosa.resample(y.mean(axis=0), orig_sr=sr, target_sr=ANALYSIS_SR)
    bpm = tempo_bpm(mono22)
    key = key_estimate(mono22)
    spectro, band_time = spectro_data(mono22)
    intro_silence, outro_silence = silence_edges(mono22)
    loudest_s = float((starts[np.argmax(values)] + WINDOW_S * sr / 2) / sr) if len(values) else None
    dc_offset = float(np.abs(y.mean(axis=1)).max())
    peaks, wave_rms = waveform(y, n)

    return {
        "duration": float(n / sr),
        "truncated": bool(total_s and total_s > MAX_ANALYSIS_S + 1),   # track was langer dan we analyseren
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
        "width_db": width,              # zij t.o.v. midden, op de drops (None = mono)
        "mono_loss_db": mono_loss,      # volumeverlies bij optellen tot mono, op de drops
        "lra": lra,                     # loudness range in LU (None = te kort)
        "loudness_curve": curve,        # loudness over de tijd, 0..1 voor de grafiek
        "bpm": bpm,                     # geschat tempo (None = niet te bepalen)
        "key": key,                     # toonsoort-schatting (None = niet te bepalen)
        "spectro": spectro,             # spectrogram voor de grafiek
        "band_time": band_time,         # dB per gebied (low/mid/high) over de tijd
        "avg_spectrum": spectrum,       # gemiddeld spectrum op de drops
        "scope": vectorscope(y, mask),  # punten voor de vectorscoop (None = mono)
        "loudness_series": {            # short-term loudness in LUFS met tijdstippen
            "times": ((starts + WINDOW_S * sr / 2) / sr).round(2).tolist(),
            "values": values.round(1).tolist(),
        },
        "stats": {
            "sample_rate": int(sr),
            "channels": int(y.shape[0]),
            "centroid_hz": brightness_hz(mono22),
            "onsets_per_s": onset_count(mono22) / (n / sr),
            "intro_silence_s": intro_silence,
            "outro_silence_s": outro_silence,
            "loudest_s": loudest_s,
        },
        "dc_offset": dc_offset,
        "peaks": peaks,
        "wave_rms": wave_rms,
    }
