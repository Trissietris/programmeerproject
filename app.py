import os
import shutil
import subprocess
import tempfile

import librosa
import numpy as np
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # max 50 MB
ALLOWED = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}
NEEDS_CONVERT = {".m4a"}  # deze formaten kan soundfile niet lezen, ffmpeg zet ze om naar wav


def find_ffmpeg():
    """Zoek ffmpeg op het systeem, of gebruik de versie van het pakket imageio-ffmpeg."""
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def convert_to_wav(src):
    out = src + ".wav"
    subprocess.run([find_ffmpeg(), "-y", "-i", src, out], check=True, capture_output=True)
    return out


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


def make_tips(r):
    tips = []
    if r["peak_db"] > -0.1:
        tips.append({"warn": True, "title": "Je track clipt",
                     "text": "De piek zit op 0 dB. Zet de master-fader omlaag."})
    elif r["peak_db"] > -1:
        tips.append({"warn": True, "title": "Weinig headroom",
                     "text": "Mik op ongeveer -3 tot -6 dB voor mastering."})
    else:
        tips.append({"warn": False, "title": "Goede headroom",
                     "text": "Je piek heeft genoeg ruimte."})

    if r["balance"]["low"] > 0.8:
        tips.append({"warn": True, "title": "Veel laag",
                     "text": "De bas en kick domineren. Probeer een high-pass op sporen die geen laag nodig hebben."})
    if not r["stereo"]:
        tips.append({"warn": True, "title": "Je bestand is mono",
                     "text": "Pan een paar sporen een stukje naar links of rechts."})
    return tips


@app.get("/")
def index():
    return render_template("index.html")


def fmt_time(seconds):
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


@app.errorhandler(413)
def too_large(_):
    return render_template("index.html", error="Het bestand is groter dan 50 MB"), 413


@app.post("/analyze")
def analyze():
    f = request.files.get("audio")
    if not f or not f.filename:
        return render_template("index.html", error="Geen bestand ontvangen"), 400

    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ALLOWED:
        return render_template("index.html", error="Bestandstype niet ondersteund"), 400

    if ext in NEEDS_CONVERT and not find_ffmpeg():
        return render_template(
            "index.html",
            error="M4A heeft ffmpeg nodig. Voer 'pip install imageio-ffmpeg' uit of upload een WAV, FLAC of MP3.",
        ), 400

    tmp = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
    tmp.close()
    f.save(tmp.name)
    paths = [tmp.name]
    try:
        path = tmp.name
        if ext in NEEDS_CONVERT:
            path = convert_to_wav(tmp.name)
            paths.append(path)
        r = analyse(path)
    except Exception:
        app.logger.exception("Analyse mislukt voor %s", f.filename)
        return render_template("index.html", error="Kon het bestand niet lezen"), 422
    finally:
        for p in paths:
            if os.path.exists(p):
                os.remove(p)

    return render_template(
        "results.html",
        filename=f.filename,
        duration=fmt_time(r["duration"]),
        peak_db=round(r["peak_db"], 1),
        rms_db=round(r["rms_db"], 1),
        tips=make_tips(r),
        balance={k: round(v * 100) for k, v in r["balance"].items()},
        peaks=r["peaks"],
    )


if __name__ == "__main__":
    app.run(debug=True)
