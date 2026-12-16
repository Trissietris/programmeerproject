"""Muzikale eigenschappen: tempo, toonsoort, helderheid, ritmische drukte en stilte."""
import librosa
import numpy as np

from .settings import (ANALYSIS_SR, CAMELOT_MAJOR, CAMELOT_MINOR, MAJOR_PROFILE, MINOR_PROFILE, NOTES, SILENCE_DB,
                       TEMPO_MAX_S)


def tempo_bpm(mono):
    """Geschat tempo in BPM, gevouwen naar 85-170. None als het niet lukt. mono staat op ANALYSIS_SR."""
    try:
        limit = TEMPO_MAX_S * ANALYSIS_SR
        if len(mono) > limit:
            start = (len(mono) - limit) // 2
            mono = mono[start:start + limit]
        onset = librosa.onset.onset_strength(y=mono, sr=ANALYSIS_SR)
        tempo, _ = librosa.beat.beat_track(onset_envelope=onset, sr=ANALYSIS_SR, start_bpm=130)
        bpm = float(np.atleast_1d(tempo)[0])
        if bpm <= 0:
            return None
        while bpm < 85:
            bpm *= 2
        while bpm >= 170:
            bpm /= 2
        return bpm
    except Exception:
        return None


def key_estimate(mono):
    """Toonsoort volgens Krumhansl-Schmuckler. De bas (onder 100 Hz) laten we weg: kick en sub zeggen weinig over de harmonie."""
    try:
        n_fft = 4096
        spec = np.abs(librosa.stft(mono, n_fft=n_fft, hop_length=2048)) ** 2
        spec[librosa.fft_frequencies(sr=ANALYSIS_SR, n_fft=n_fft) < 100] = 0
        chroma = librosa.feature.chroma_stft(S=spec, sr=ANALYSIS_SR, n_fft=n_fft)
        profile = chroma.mean(axis=1)
        if profile.std() < 1e-9:
            return None
        scores = []
        for mode, base, camelot in (("majeur", MAJOR_PROFILE, CAMELOT_MAJOR), ("mineur", MINOR_PROFILE, CAMELOT_MINOR)):
            for tonic in range(12):
                c = float(np.corrcoef(profile, np.roll(base, tonic))[0, 1])
                scores.append((c, tonic, mode, camelot[tonic]))
        scores.sort(reverse=True)
        best, second = scores[0], scores[1]
        return {
            "name": f"{NOTES[best[1]]} {best[2]}",
            "tonic": best[1],
            "camelot": best[3],
            "confidence": best[0],
            "margin": best[0] - second[0],
            "chroma": (profile / profile.max()).round(3).tolist(),
            "notes": NOTES,
        }
    except Exception:
        return None


def silence_edges(mono):
    """(seconden stilte aan het begin, seconden stilte aan het einde)."""
    rms = librosa.feature.rms(y=mono, frame_length=2048, hop_length=512)[0]
    loud = np.flatnonzero(rms > 10 ** (SILENCE_DB / 20))
    if len(loud) == 0:
        return 0.0, 0.0
    hop = 512 / ANALYSIS_SR
    return float(loud[0] * hop), float((len(rms) - 1 - loud[-1]) * hop)


def brightness_hz(mono):
    """Gemiddelde frequentie van het spectrum (spectrale centroid). mono staat op ANALYSIS_SR."""
    return float(librosa.feature.spectral_centroid(y=mono, sr=ANALYSIS_SR).mean())


def onset_count(mono):
    """Aantal aanslagen (kicks, hats, noten). mono staat op ANALYSIS_SR."""
    return len(librosa.onset.onset_detect(y=mono, sr=ANALYSIS_SR))
