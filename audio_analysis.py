"""Het rekenwerk: metingen uit een audiobestand halen."""
import base64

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


def silence_edges(mono):
    """(seconden stilte aan het begin, seconden stilte aan het einde)."""
    rms = librosa.feature.rms(y=mono, frame_length=2048, hop_length=512)[0]
    loud = np.flatnonzero(rms > 10 ** (SILENCE_DB / 20))
    if len(loud) == 0:
        return 0.0, 0.0
    hop = 512 / ANALYSIS_SR
    return float(loud[0] * hop), float((len(rms) - 1 - loud[-1]) * hop)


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


def analyse(path, light=False):
    """Analyseer een audiobestand.

    light=True doet alleen wat nodig is voor referentietracks (frequentiebalans en tempo) en is ruim twee
    keer zo snel. De rest van de sleutels ontbreekt dan in het resultaat.
    """
    try:
        total_s = librosa.get_duration(path=path)
    except Exception:
        total_s = None
    # mono=False behoudt beide kanalen; sr=None behoudt de originele samplerate
    y, sr = librosa.load(path, sr=None, mono=False, duration=MAX_ANALYSIS_S)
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

    if light:
        f, psd = mask_psd(y, mask, sr)
        mono22 = librosa.resample(y.mean(axis=0), orig_sr=sr, target_sr=ANALYSIS_SR)
        return {"balance": band_balance(f, psd), "bpm": tempo_bpm(mono22), "lufs": lufs}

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
    centroid = float(librosa.feature.spectral_centroid(y=mono22, sr=ANALYSIS_SR).mean())
    onsets = len(librosa.onset.onset_detect(y=mono22, sr=ANALYSIS_SR))
    intro_silence, outro_silence = silence_edges(mono22)
    loudest_s = float((starts[np.argmax(values)] + WINDOW_S * sr / 2) / sr) if len(values) else None
    dc_offset = float(np.abs(y.mean(axis=1)).max())

    # Golfvorm: per stukje de hoogste piek (over beide kanalen) en de RMS ("body" van het geluid)
    idx = np.linspace(0, n, WAVE_POINTS, endpoint=False).astype(int)
    counts = np.diff(np.append(idx, n))
    peak = np.maximum.reduceat(np.abs(y).max(axis=0), idx)
    rms = np.sqrt(np.add.reduceat((y ** 2).mean(axis=0), idx) / counts)
    top = float(peak.max()) or 1.0
    peaks = (peak / top).round(3).tolist()
    wave_rms = (rms / top).round(3).tolist()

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
        "spectro": spectro,             # mel-spectrogram voor de grafiek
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
            "centroid_hz": centroid,
            "onsets_per_s": onsets / (n / sr),
            "intro_silence_s": intro_silence,
            "outro_silence_s": outro_silence,
            "loudest_s": loudest_s,
        },
        "dc_offset": dc_offset,
        "peaks": peaks,
        "wave_rms": wave_rms,
    }