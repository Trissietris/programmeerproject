"""Flask-routes. De logica zit in audio_loader, audio_analysis en audio_feedback."""
import logging
import os
import tempfile
import threading
import warnings
from contextlib import contextmanager

from flask import Flask, redirect, render_template, request, url_for

from audio_analysis import MAX_ANALYSIS_S, analyse
from audio_feedback import (BAND_LABELS, COOKIE_MAX_AGE, COOKIE_NAME, GENRE_INFO, GENRE_NAMES, GENRES, KINDS,
                            balance_rows, decode_references, encode_references, fmt_time, get_reference,
                            guess_kind, make_metrics, make_stats, make_summary, make_tips, propose_reference,
                            with_reference, without_reference)
from audio_loader import check_extension, prepared_audio

app = Flask(__name__)

MAX_FILE_BYTES = 50 * 1024 * 1024          # per bestand
MAX_REF_TRACKS = 10                        # referentietracks per keer
MIN_REF_TRACKS = 3
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_BYTES * MAX_REF_TRACKS  # totaal per upload; per bestand controleren we zelf

# Een analyse kost rekentijd en geheugen. Meer dan een paar tegelijk laat de server vastlopen,
# dus de rest wacht even en krijgt anders een vriendelijke melding.
MAX_CONCURRENT = int(os.environ.get("MIXHULP_MAX_JOBS", "2"))
QUEUE_WAIT_S = int(os.environ.get("MIXHULP_QUEUE_WAIT", "30"))
_slots = threading.BoundedSemaphore(MAX_CONCURRENT)


class Busy(Exception):
    """Alle analyseplekken zijn bezet."""


@contextmanager
def analysis_slot():
    if not _slots.acquire(timeout=QUEUE_WAIT_S):
        raise Busy()
    try:
        yield
    finally:
        _slots.release()


BUSY_MESSAGE = "Het is even druk bij Mixhulp. Probeer het over een minuutje opnieuw."


def warm_up():
    """Draai een korte analyse bij het opstarten, zodat de eerste echte bezoeker niet op de opstarttijd
    van librosa (numba-compilatie) hoeft te wachten."""
    try:
        import numpy as np
        import soundfile as sf
        t = np.linspace(0, 4, 4 * 22050, endpoint=False)
        tone = (0.3 * np.sin(2 * np.pi * 60 * t) * (np.sin(2 * np.pi * 2 * t) > 0)).astype("float32")
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings():
            warnings.simplefilter("ignore")        # een kunstmatige toon geeft librosa-waarschuwingen die niets betekenen
            path = os.path.join(tmp, "warmup.wav")
            sf.write(path, np.stack([tone, tone], axis=1), 22050)
            analyse(path)
            analyse(path, light=True)
    except Exception:
        logging.getLogger(__name__).exception("Opwarmen mislukt (geen probleem, alleen de eerste analyse is trager)")


threading.Thread(target=warm_up, daemon=True).start()


def file_too_big(f):
    f.stream.seek(0, os.SEEK_END)
    size = f.stream.tell()
    f.stream.seek(0)
    return size > MAX_FILE_BYTES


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

    f = request.files.get("audio")
    if not f or not f.filename:
        return upload_error("Geen bestand ontvangen", 400, genre)

    ext = os.path.splitext(f.filename)[1].lower()
    error = check_extension(ext)
    if error:
        return upload_error(error, 400, genre)
    if file_too_big(f):
        return upload_error("Het bestand is groter dan 50 MB", 413, genre)

    try:
        with analysis_slot(), prepared_audio(f, ext) as path:
            r = analyse(path)
    except Busy:
        return upload_error(BUSY_MESSAGE, 503, genre)
    except Exception:
        app.logger.exception("Analyse mislukt voor %s", f.filename)
        return upload_error("Kon het bestand niet lezen", 422, genre)

    ref = get_reference(genre, user_references())

    # We raden of dit een mix of een master is; op de resultatenpagina kan de gebruiker wisselen.
    detected, kind_why = guess_kind(r)
    variants = {}
    for kind in KINDS:
        tips = make_tips(r, kind, genre, ref)
        variants[kind] = {"tips": tips, "summary": make_summary(tips, genre)}
    return render_template(
        "results.html",
        filename=f.filename,
        duration=fmt_time(r["duration"]),
        truncated=r["truncated"],
        max_minutes=MAX_ANALYSIS_S // 60,
        genre_name=GENRE_NAMES[genre],
        variants=variants,
        detected=detected,
        kind_why=kind_why,
        metrics=make_metrics(r, genre, ref),
        balance=balance_rows(r["balance"], ref),
        reference=ref,
        peaks=r["peaks"],
        wave_rms=r["wave_rms"],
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


# --- Eigen referenties instellen (optioneel) ---

SHORT_BANDS = {"sub": "Sub", "bass": "Bas", "low_mid": "Laag-mid", "mid": "Midden", "presence": "Presence", "high": "Hoog"}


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
    files = [f for f in request.files.getlist("audio") if f and f.filename]
    if len(files) < MIN_REF_TRACKS:
        return calibrate_page(400, error=f"Upload minstens {MIN_REF_TRACKS} referentietracks (liefst 5 of meer)", selected=genre)
    if len(files) > MAX_REF_TRACKS:
        return calibrate_page(400, error=f"Upload maximaal {MAX_REF_TRACKS} tracks tegelijk", selected=genre)

    rows, skipped = [], []
    for f in files:
        ext = os.path.splitext(f.filename)[1].lower()
        error = check_extension(ext) or ("Groter dan 50 MB" if file_too_big(f) else None)
        if error:
            skipped.append((f.filename, error))
            continue
        try:
            with analysis_slot(), prepared_audio(f, ext) as path:
                r = analyse(path, light=True)      # alleen frequentiebalans en tempo: ruim twee keer zo snel
        except Busy:
            return calibrate_page(503, error=BUSY_MESSAGE, selected=genre)
        except Exception:
            app.logger.exception("Kalibratie: analyse mislukt voor %s", f.filename)
            skipped.append((f.filename, "Kon het bestand niet lezen"))
            continue
        rows.append({"name": f.filename, "balance": r["balance"], "bpm": r["bpm"]})

    if len(rows) < MIN_REF_TRACKS:
        detail = "; ".join(f"{n}: {why}" for n, why in skipped)
        return calibrate_page(400, error=f"Te weinig bruikbare tracks ({len(rows)}). {detail}", selected=genre)

    bpms = [row["bpm"] for row in rows if row["bpm"]]
    return render_template(
        "calibrate_review.html",
        genre=genre,
        genre_name=GENRE_NAMES[genre],
        bands=[{"key": k, "short": SHORT_BANDS[k]} for k, _ in BAND_LABELS],
        rows=rows,
        skipped=skipped,
        proposal=propose_reference([row["balance"] for row in rows], bpms, genre),
        current=get_reference(genre, user_references()),
        bpm_spread=(max(bpms) - min(bpms)) if bpms else 0,
        few=len(rows) < 5,
    )


@app.post("/calibrate/save")
def calibrate_save():
    genre = request.form.get("genre")
    if genre not in GENRES:
        return calibrate_page(400, error="Kies eerst een genre")
    try:
        bands = {}
        for key, _ in BAND_LABELS:
            lo, hi = float(request.form[f"{key}_lo"]), float(request.form[f"{key}_hi"])
            if not -80 <= lo < hi <= 0:
                raise ValueError(key)
            bands[key] = (round(lo, 1), round(hi, 1))
        bpm = (float(request.form["bpm_lo"]), float(request.form["bpm_hi"]))
        if not 40 <= bpm[0] < bpm[1] <= 220:
            raise ValueError("bpm")
        n = max(0, min(MAX_REF_TRACKS, int(request.form.get("n", "0"))))
    except (KeyError, ValueError):
        return calibrate_page(400, error="Ongeldige waarden: elke ondergrens moet lager zijn dan de bovengrens (bands tussen -80 en 0 dB, tempo tussen 40 en 220 BPM)", selected=genre)
    custom = with_reference(user_references(), genre, bpm, bands, n)
    return store_references(redirect(url_for("calibrate", saved=genre)), custom)


@app.post("/calibrate/reset")
def calibrate_reset():
    genre = request.form.get("genre")
    custom = without_reference(user_references(), genre) if genre in GENRES else user_references()
    return store_references(redirect(url_for("calibrate", reset=genre)), custom)


if __name__ == "__main__":
    app.run(debug=True)