"""
Referenties afstellen op tracks die jij goed vindt klinken: analyseren, een voorstel maken, waarden controleren.

Wordt gebruikt door de website (pagina /calibrate) en als los script om de standaardwaarden voor alle
bezoekers af te stellen:

    python audio_calibrate.py map_met_referentietracks
    python audio_calibrate.py map_met_referentietracks speed_garage

Het script analyseert alle audiobestanden in de map, toont de frequentiebalans per track en print een blok
dat je in audio_genres.py kunt zetten bij DEFAULT_REFERENCES. Gebruik minstens 5 tracks per genre, het liefst
commercieel uitgebrachte tracks (die zijn gemasterd, de balans klopt dus voor een eindproduct).
"""
import logging
import os
import sys

from audio_analysis import analyse
from audio_genres import BAND_LABELS, BAND_SHORT, GENRE_NAMES, GENRES
from audio_jobs import Busy, analysis_slot
from audio_loader import ALLOWED, check_extension, file_extension, file_too_big, prepared_audio
from audio_references import EXTRAS, get_reference, propose_reference

MIN_REF_TRACKS = 3
MAX_REF_TRACKS = 10
INVALID_VALUES_MESSAGE = (
    "Ongeldige waarden: elke ondergrens moet lager zijn dan de bovengrens "
    "(bands tussen -80 en 0 dB, tempo tussen 40 en 220 BPM)"
)

log = logging.getLogger(__name__)


class CalibrationError(Exception):
    """Iets dat de bezoeker moet weten (te weinig tracks, ongeldige bestanden). De tekst is de melding."""


def analyse_uploads(uploads):
    """Analyseer geüploade referentietracks (licht: frequentiebalans, tempo en de extra metingen uit EXTRAS).

    Geeft (rows, skipped). rows: lijst met {"name", "balance", "bpm", "extras"}. skipped: lijst met (naam, reden).
    Geeft CalibrationError bij te weinig of te veel tracks, en audio_jobs.Busy als de server vol zit.
    """
    if len(uploads) < MIN_REF_TRACKS:
        raise CalibrationError(f"Upload minstens {MIN_REF_TRACKS} referentietracks (liefst 5 of meer)")
    if len(uploads) > MAX_REF_TRACKS:
        raise CalibrationError(f"Upload maximaal {MAX_REF_TRACKS} tracks tegelijk")

    rows, skipped = [], []
    for upload in uploads:
        ext = file_extension(upload.filename)
        error = check_extension(ext) or ("Groter dan 50 MB" if file_too_big(upload) else None)
        if error:
            skipped.append((upload.filename, error))
            continue
        try:
            with analysis_slot(), prepared_audio(upload, ext) as path:
                r = analyse(path, light=True)
        except Busy:
            raise                                # "server vol" is aan de aanroeper om te melden
        except Exception:
            log.exception("Kalibratie: analyse mislukt voor %s", upload.filename)
            skipped.append((upload.filename, "Kon het bestand niet lezen"))
            continue
        rows.append({"name": upload.filename, "balance": r["balance"], "bpm": r["bpm"], "extras": measured_extras(r)})

    if len(rows) < MIN_REF_TRACKS:
        detail = "; ".join(f"{name}: {why}" for name, why in skipped)
        raise CalibrationError(f"Te weinig bruikbare tracks ({len(rows)}). {detail}")
    return rows, skipped


def measured_extras(r):
    """De extra metingen van een referentietrack als {extra-key: waarde}; None = niet te meten (bijv. mono)."""
    return {e["key"]: r.get(e["measure"]) for e in EXTRAS}


def build_review(rows, skipped, genre, custom_references=None):
    """Alles voor de pagina waar de bezoeker het voorstel controleert (calibrate_review.html)."""
    bpms = [row["bpm"] for row in rows if row["bpm"]]
    measured = {e["key"]: [row["extras"][e["key"]] for row in rows] for e in EXTRAS}
    proposal = propose_reference([row["balance"] for row in rows], bpms, genre, measured)
    return {
        "genre": genre,
        "genre_name": GENRE_NAMES[genre],
        "bands": [{"key": key, "short": BAND_SHORT[key]} for key, _ in BAND_LABELS],
        "rows": rows,
        "skipped": skipped,
        "proposal": proposal,
        "extras": [e for e in EXTRAS if e["key"] in proposal["extras"]],   # alleen wat we konden meten
        "current": get_reference(genre, custom_references),
        "bpm_spread": (max(bpms) - min(bpms)) if bpms else 0,
        "few": len(rows) < 5,
    }


def parse_reference_form(form):
    """Lees en controleer de waarden die de bezoeker heeft ingevuld.

    Geeft (bpm, bands, n, extras): bpm is (laag, hoog), bands is {band: (laag, hoog)}, n het aantal tracks,
    extras is {extra-key: (laag, hoog)} voor de extra bereiken die zijn ingevuld; laat je
    beide velden leeg, dan gebruikt die tip weer zijn vaste grens.
    Geeft ValueError als iets ontbreekt of niet klopt.
    """
    try:
        bands = {}
        for key, _ in BAND_LABELS:
            lo, hi = float(form[f"{key}_lo"]), float(form[f"{key}_hi"])
            if not -80 <= lo < hi <= 0:
                raise ValueError(key)
            bands[key] = (round(lo, 1), round(hi, 1))
        bpm = (float(form["bpm_lo"]), float(form["bpm_hi"]))
        if not 40 <= bpm[0] < bpm[1] <= 220:
            raise ValueError("bpm")
        n = max(0, min(MAX_REF_TRACKS, int(form.get("n", "0"))))
        extras = {}
        for e in EXTRAS:                 # optioneel: leeg (of niet op het formulier) = vaste grens gebruiken
            if not (form.get(f"{e['key']}_lo") or "").strip() and not (form.get(f"{e['key']}_hi") or "").strip():
                continue
            lo, hi = float(form[f"{e['key']}_lo"]), float(form[f"{e['key']}_hi"])
            low, high = e["limits"]
            if not low <= lo < hi <= high:
                raise ValueError(e["key"])
            extras[e["key"]] = (round(lo, 1), round(hi, 1))
    except KeyError as exc:
        raise ValueError(str(exc)) from exc
    return bpm, bands, n, extras


# --- Gebruik als script ---

def analyse_folder(folder):
    """Analyseer alle audiobestanden in een map. Geeft (namen, balansen, tempo's, extra metingen)."""
    files = sorted(f for f in os.listdir(folder) if file_extension(f) in ALLOWED)
    names, balances, bpms, extras = [], [], [], []
    for name in files:
        print(f"Analyseren: {name}")
        r = analyse(os.path.join(folder, name), light=True)
        names.append(name)
        balances.append(r["balance"])
        extras.append(measured_extras(r))
        if r["bpm"]:
            bpms.append(r["bpm"])
    return names, balances, bpms, extras


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    folder = sys.argv[1]
    genre = sys.argv[2] if len(sys.argv) > 2 else None
    if genre and genre not in GENRES:
        print(f"Onbekend genre '{genre}'. Kies uit: {', '.join(GENRES)}")
        return

    names, balances, bpms, extras = analyse_folder(folder)
    if not names:
        print("Geen audiobestanden gevonden.")
        return

    print("\nBalans per track (dB):")
    print("  " + "  ".join(f"{key:>9}" for key, _ in BAND_LABELS))
    for name, balance in zip(names, balances):
        print("  " + "  ".join(f"{balance[key]:9.1f}" for key, _ in BAND_LABELS) + f"   {name}")

    measured = {e["key"]: [x[e["key"]] for x in extras] for e in EXTRAS}
    proposal = propose_reference(balances, bpms, genre or "house", measured)
    bands = ", ".join(f'"{key}": {proposal["bands"][key]}' for key, _ in BAND_LABELS)
    extra = ", ".join(f'"{key}": {value}' for key, value in proposal["extras"].items())
    print(f"\nVoorstel{' voor ' + genre if genre else ''} (laagste en hoogste waarde plus een marge):\n")
    print(f'    "{genre or "genre"}": {{\n        "bpm": {proposal["bpm"]},\n        "bands": {{{bands}}},')
    if extra:
        print(f'        "extras": {{{extra}}},   # optioneel: stereobreedte, loudness range, en voor masters loudness en PLR')
    print('    },')


if __name__ == "__main__":
    main()
