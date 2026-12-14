"""Flask-routes. De logica zit in audio_loader, audio_analysis en audio_feedback."""
import os

from flask import Flask, render_template, request

from audio_analysis import analyse
from audio_feedback import (GENRE_INFO, GENRE_NAMES, GENRES, KINDS, balance_rows, fmt_time, guess_kind,
                            make_metrics, make_stats, make_summary, make_tips)
from audio_loader import check_extension, prepared_audio

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # max 50 MB


def upload_error(message, status, genre=None):
    return render_template("index.html", error=message, genres=GENRE_INFO, selected=genre), status


@app.errorhandler(413)
def too_large(_):
    return upload_error("Het bestand is groter dan 50 MB", 413)


@app.get("/")
def index():
    return render_template("index.html", genres=GENRE_INFO, selected=None)


@app.post("/analyze")
def analyze():
    genre = request.form.get("genre")
    if genre not in GENRES:
        return upload_error("Kies eerst een genre", 400)

    f = request.files.get("audio")
    if not f or not f.filename:
        return upload_error("Geen bestand ontvangen", 400, genre)

    ext = os.path.splitext(f.filename)[1].lower()
    error = check_extension(ext)
    if error:
        return upload_error(error, 400, genre)

    try:
        with prepared_audio(f, ext) as path:
            r = analyse(path)
    except Exception:
        app.logger.exception("Analyse mislukt voor %s", f.filename)
        return upload_error("Kon het bestand niet lezen", 422, genre)

    # We raden of dit een mix of een master is; op de resultatenpagina kan de gebruiker wisselen.
    detected, kind_why = guess_kind(r)
    variants = {}
    for kind in KINDS:
        tips = make_tips(r, kind, genre)
        variants[kind] = {"tips": tips, "summary": make_summary(tips, genre)}
    return render_template(
        "results.html",
        filename=f.filename,
        duration=fmt_time(r["duration"]),
        genre_name=GENRE_NAMES[genre],
        variants=variants,
        detected=detected,
        kind_why=kind_why,
        metrics=make_metrics(r, genre),
        balance=balance_rows(r["balance"], genre),
        peaks=r["peaks"],
        curve=r["loudness_curve"],
        stats=make_stats(r),
        key=r["key"],
        charts={
            "duration": r["duration"],
            "lufs": r["lufs"],
            "spectro": r["spectro"],
            "band_time": r["band_time"],
            "avg_spectrum": r["avg_spectrum"],
            "loudness": r["loudness_series"],
            "scope": r["scope"],
            "key": r["key"],
        },
    )

if __name__ == "__main__":
    app.run(debug=True)