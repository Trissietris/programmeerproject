"""Flask-routes. De logica zit in audio_loader, audio_analysis en audio_feedback."""
import os

from flask import Flask, render_template, request

from audio_analysis import analyse
from audio_feedback import GENRES, KINDS, balance_rows, fmt_time, make_tips
from audio_loader import check_extension, prepared_audio

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # max 50 MB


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
    error = check_extension(ext)
    if error:
        return upload_error(error, 400)

    # Keuzes uit het formulier; zonder keuze geldt "mix" en "house"
    kind = request.form.get("kind", "mix")
    genre = request.form.get("genre", "house")
    if kind not in KINDS or genre not in GENRES:
        return upload_error("Ongeldige keuze", 400)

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
        plr=round(r["plr_drop"], 1),
        tips=make_tips(r, kind, genre),
        balance=balance_rows(r["balance"]),
        peaks=r["peaks"],
    )


if __name__ == "__main__":
    app.run(debug=True)