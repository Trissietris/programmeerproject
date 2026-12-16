from flask import Flask, redirect, render_template, request, url_for

from audio_analysis import MAX_ANALYSIS_S, analyse
from audio_calibrate import (INVALID_VALUES_MESSAGE, MAX_REF_TRACKS, CalibrationError, analyse_uploads,
                             build_review, parse_reference_form)
from audio_feedback import build_report
from audio_genres import GENRE_INFO, GENRES
from audio_jobs import BUSY_MESSAGE, Busy, analysis_slot, start_warm_up
from audio_loader import MAX_FILE_BYTES, check_extension, file_extension, file_too_big, prepared_audio
from audio_references import (COOKIE_MAX_AGE, COOKIE_NAME, decode_references, encode_references, get_reference,
                              with_reference, without_reference)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_BYTES * MAX_REF_TRACKS  # totaal per upload; per bestand controleren we zelf

start_warm_up()


# --- Eigen referenties van de bezoeker: alleen in een cookie in zijn eigen browser ---

def user_references():
    return decode_references(request.cookies.get(COOKIE_NAME))


def store_references(response, custom):
    if custom:
        response.set_cookie(COOKIE_NAME, encode_references(custom), max_age=COOKIE_MAX_AGE,
                            httponly=True, samesite="Lax", secure=request.is_secure)
    else:
        response.delete_cookie(COOKIE_NAME)
    return response


# --- Voorpagina en analyse ---

def index_page(status=200, **context):
    context.setdefault("selected", None)
    return render_template("index.html", genres=GENRE_INFO, custom_genres=sorted(user_references()), **context), status


def upload_error(message, status, genre=None):
    return index_page(status, error=message, selected=genre)


@app.errorhandler(413)
def too_large(_):
    return upload_error("De upload is te groot (max. 50 MB per bestand)", 413)


@app.get("/")
def index():
    return index_page()


@app.post("/analyze")
def analyze():
    genre = request.form.get("genre")
    if genre not in GENRES:
        return upload_error("Kies eerst een genre", 400)

    upload = request.files.get("audio")
    if not upload or not upload.filename:
        return upload_error("Geen bestand ontvangen", 400, genre)

    ext = file_extension(upload.filename)
    error = check_extension(ext)
    if error:
        return upload_error(error, 400, genre)
    if file_too_big(upload):
        return upload_error("Het bestand is groter dan 50 MB", 413, genre)

    try:
        with analysis_slot(), prepared_audio(upload, ext) as path:
            r = analyse(path)
    except Busy:
        return upload_error(BUSY_MESSAGE, 503, genre)
    except Exception:
        app.logger.exception("Analyse mislukt voor %s", upload.filename)
        return upload_error("Kon het bestand niet lezen", 422, genre)

    report = build_report(r, genre, upload.filename, user_references(), max_minutes=MAX_ANALYSIS_S // 60)
    return render_template("results.html", **report)


# --- Eigen referenties instellen (optioneel) ---

def calibrate_page(status=200, **context):
    custom = user_references()
    genres = []
    for g in GENRE_INFO:
        ref = get_reference(g["id"], custom)
        genres.append({**g, "custom": ref["custom"], "n": ref["n"], "updated": ref["updated"]})
    return render_template("calibrate.html", genres=genres, max_tracks=MAX_REF_TRACKS, **context), status


@app.get("/calibrate")
def calibrate():
    genre = request.args.get("genre")
    return calibrate_page(saved=request.args.get("saved"), reset=request.args.get("reset"),
                          selected=genre if genre in GENRES else None)


@app.post("/calibrate/analyze")
def calibrate_analyze():
    genre = request.form.get("genre")
    if genre not in GENRES:
        return calibrate_page(400, error="Kies eerst een genre")

    uploads = [f for f in request.files.getlist("audio") if f and f.filename]
    try:
        rows, skipped = analyse_uploads(uploads)
    except Busy:
        return calibrate_page(503, error=BUSY_MESSAGE, selected=genre)
    except CalibrationError as error:
        return calibrate_page(400, error=str(error), selected=genre)

    return render_template("calibrate_review.html", **build_review(rows, skipped, genre, user_references()))


@app.post("/calibrate/save")
def calibrate_save():
    genre = request.form.get("genre")
    if genre not in GENRES:
        return calibrate_page(400, error="Kies eerst een genre")
    try:
        bpm, bands, n, extras = parse_reference_form(request.form)
    except ValueError:
        return calibrate_page(400, error=INVALID_VALUES_MESSAGE, selected=genre)

    custom = with_reference(user_references(), genre, bpm, bands, n, extras)
    return store_references(redirect(url_for("calibrate", saved=genre)), custom)


@app.post("/calibrate/reset")
def calibrate_reset():
    genre = request.form.get("genre")
    custom = without_reference(user_references(), genre) if genre in GENRES else user_references()
    return store_references(redirect(url_for("calibrate", reset=genre)), custom)


if __name__ == "__main__":
    app.run(debug=True)
