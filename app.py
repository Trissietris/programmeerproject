"""Flask-routes. De logica zit in audio_loader, analysis en tips."""
import os

from flask import Flask, render_template, request

from audio_analysis import analyse
from audio_loader import ALLOWED, NEEDS_CONVERT, find_ffmpeg, prepared_audio
from feedback import make_tips

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # max 50 MB


def fmt_time(seconds):
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


def upload_error(message, status):
    return render_template("index.html", error=message), status


@app.errorhandler(413)
def too_large(_):
    return upload_error("Het bestand is groter dan 50 MB", 413)


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/analyze")
def analyze():
    f = request.files.get("audio")
    if not f or not f.filename:
        return upload_error("Geen bestand ontvangen", 400)

    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ALLOWED:
        return upload_error("Bestandstype niet ondersteund", 400)

    if ext in NEEDS_CONVERT and not find_ffmpeg():
        return upload_error(
            "M4A heeft ffmpeg nodig. Voer 'pip install imageio-ffmpeg' uit of upload een WAV, FLAC of MP3.",
            400,
        )

    try:
        with prepared_audio(f, ext) as path:
            r = analyse(path)
    except Exception:
        app.logger.exception("Analyse mislukt voor %s", f.filename)
        return upload_error("Kon het bestand niet lezen", 422)

    return render_template(
        "results.html",
        filename=f.filename,
        duration=fmt_time(r["duration"]),
        lufs=round(r["lufs"], 1),
        true_peak=round(r["true_peak_db"], 1),
        plr=round(r["plr"], 1),
        tips=make_tips(r),
        balance={k: round(v * 100) for k, v in r["balance"].items()},
        peaks=r["peaks"],
    )


if __name__ == "__main__":
    app.run(debug=True)