"""Alle instellingen van de analyse op een plek: drempels, samplerates en vaste tabellen."""
import numpy as np

CLIP_LEVEL = 0.999     # vanaf hier tellen we een sample als geclipt
CLIP_MIN_RUN = 3       # pas bij zoveel opeenvolgende samples telt het als clipping
WINDOW_S = 3           # lengte van een short-term venster (seconden)
HOP_S = 1              # stap tussen vensters (seconden)
LOUD_SHARE = 0.3       # de luidste 30% van de vensters noemen we "de drops"
LOW_CUTOFF_HZ = 120    # onder deze frequentie hoort de bas mono te zijn
MIN_DURATION_S = 0.5   # pyloudnorm heeft minstens 0,4 s nodig
TEMPO_MAX_S = 120      # tempo meten we op maximaal zoveel seconden uit het midden
MAX_ANALYSIS_S = 600   # langere tracks analyseren we alleen de eerste 10 minuten van (geheugen en rekentijd)
WAVE_POINTS = 1200     # meetpunten in de golfvorm
CURVE_POINTS = 100     # punten in de loudness-grafiek
ANALYSIS_SR = 22050    # samplerate voor tempo, toonsoort en spectrogram
TIME_FRAMES = 800      # kolommen in het spectrogram en de energie-over-tijd grafiek
N_BINS = 240           # frequentierijen in het spectrogram (log-schaal, 30 Hz tot 11 kHz)
SCOPE_POINTS = 1500    # punten in de vectorscoop
SILENCE_DB = -60       # onder dit niveau (RMS) noemen we het stilte

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
# Krumhansl-Schmuckler toonsoortprofielen
MAJOR_PROFILE = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR_PROFILE = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])
# Camelot-wiel (voor DJ's), per toonaard vanaf C
CAMELOT_MAJOR = ["8B", "3B", "10B", "5B", "12B", "7B", "2B", "9B", "4B", "11B", "6B", "1B"]
CAMELOT_MINOR = ["5A", "12A", "7A", "2A", "9A", "4A", "11A", "6A", "1A", "8A", "3A", "10A"]

BANDS = {
    "sub": (20, 60),
    "bass": (60, 120),
    "low_mid": (120, 500),
    "mid": (500, 2000),
    "presence": (2000, 6000),
    "high": (6000, 20000),
}
