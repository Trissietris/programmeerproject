"""
Eigen referenties van een bezoeker: opslaan in een cookie, teruglezen en een voorstel maken.

DEFAULT_REFERENCES (in audio_genres) geldt voor iedereen. Een bezoeker kan via /calibrate zijn eigen referenties
instellen; die staan alleen in een cookie in zijn eigen browser, nooit op de server. Dit bestand bevat alleen
de logica daarvoor, geen Flask.
"""
import base64
import json
import math
from datetime import date

from audio_genres import BAND_LABELS, DEFAULT_REFERENCES, GENRES

# --- Eigen referenties per bezoeker: staan in een cookie, nooit op de server ---

COOKIE_NAME = "mixhulp_refs"
COOKIE_MAX_AGE = 365 * 24 * 3600     # een jaar
COOKIE_MAX_CHARS = 4000              # cookies zijn max. ca. 4 KB; langer negeren we

# Extra bereiken naast frequentiebalans en tempo. Allemaal optioneel: ontbreken ze (standaardwaarden, oude
# cookies, mono-referenties), dan gebruiken de tips hun vaste grenzen.
#   key:         naam in de cookie en in het formulier
#   measure:     sleutel in het resultaat van audio_analysis.analyse()
#   limits:      wat een geldige waarde is (controle op de cookie en het formulier)
#   margin:      marge rond de laagste en hoogste meting (met 5 of meer tracks; met minder 1,5x zo groot)
#   master_only: alleen gebruiken als de track als master wordt beoordeeld (een mix hoort zachter te zijn)
EXTRAS = [
    {"key": "width", "measure": "width_db", "label": "Stereobreedte", "unit": "dB", "limits": (-40, 0),
     "margin": 2.0, "master_only": False},
    {"key": "lra", "measure": "lra", "label": "Loudness range", "unit": "LU", "limits": (0, 30),
     "margin": 1.0, "master_only": False},
    {"key": "lufs", "measure": "lufs", "label": "Loudness", "unit": "LUFS", "limits": (-40, 0),
     "margin": 1.0, "master_only": True},
    {"key": "plr", "measure": "plr_drop", "label": "Dynamiek (PLR)", "unit": "dB", "limits": (0, 30),
     "margin": 1.0, "master_only": True},
]
EXTRA_KEYS = {e["key"]: e for e in EXTRAS}


def _valid_custom(entry):
    """Is dit een bruikbare eigen referentie? Streng, want de waarde komt uit een cookie en kan van alles zijn."""
    try:
        lo, hi = entry["bpm"]
        if not (40 <= lo < hi <= 220):
            return False
        for key, _ in BAND_LABELS:
            lo, hi = entry["bands"][key]
            if not (-80 <= lo < hi <= 0):
                return False
        for key, (lo, hi) in entry.get("extras", {}).items():
            low, high = EXTRA_KEYS[key]["limits"]
            if not (low <= lo < hi <= high):
                return False
        return True
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def decode_references(raw):
    """Cookie-tekst naar {genre: entry}. Wat niet klopt wordt genegeerd; nooit een fout."""
    if not raw or len(raw) > COOKIE_MAX_CHARS:
        return {}
    try:
        data = json.loads(base64.urlsafe_b64decode(raw.encode("ascii") + b"=" * (-len(raw) % 4)))
    except (ValueError, UnicodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {g: e for g, e in data.items() if g in GENRES and isinstance(e, dict) and _valid_custom(e)}


def encode_references(custom):
    """{genre: entry} naar cookie-tekst (compacte JSON, base64)."""
    text = json.dumps(custom, separators=(",", ":"))
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=")


def get_reference(genre, custom=None):
    """Referentie voor een genre: de eigen referentie van de bezoeker als die er is, anders de standaard.

    custom is wat decode_references teruggaf. Geeft {"bpm", "bands", "extras", "custom", "n", "updated"}.
    extras bevat alleen de extra bereiken die er zijn (zie EXTRAS), als {key: (laag, hoog)}.
    """
    entry = (custom or {}).get(genre)
    if entry and _valid_custom(entry):
        return {
            "bpm": tuple(entry["bpm"]),
            "bands": {k: tuple(v) for k, v in entry["bands"].items()},
            "extras": {k: tuple(v) for k, v in entry.get("extras", {}).items()},
            "custom": True,
            "n": entry.get("n"),
            "updated": entry.get("updated"),
        }
    base = DEFAULT_REFERENCES[genre]
    return {"bpm": base["bpm"], "bands": base["bands"], "extras": dict(base.get("extras", {})),
            "custom": False, "n": None, "updated": None}


def with_reference(custom, genre, bpm, bands, n, extras=None):
    """Nieuwe versie van de eigen referenties met dit genre toegevoegd of vervangen."""
    out = dict(custom or {})
    out[genre] = {
        "bpm": list(bpm),
        "bands": {k: list(v) for k, v in bands.items()},
        "n": int(n),
        "updated": date.today().isoformat(),
    }
    if extras:
        out[genre]["extras"] = {k: list(v) for k, v in extras.items()}
    return out


def without_reference(custom, genre):
    return {g: e for g, e in (custom or {}).items() if g != genre}


def _propose_extra(values, extra, few):
    """Bereik voor een extra meting: laagste tot hoogste waarde plus marge, afgerond op halven."""
    margin = extra["margin"] * (1.5 if few else 1.0)
    low, high = extra["limits"]
    lo = max(low, math.floor((min(values) - margin) * 2) / 2)
    hi = min(high, math.ceil((max(values) + margin) * 2) / 2)
    return (lo, hi) if lo < hi else None


def propose_reference(balances, bpms, genre, measured=None):
    """Voorstel voor referentiebereiken uit een lijst referentietracks.

    balances: lijst met dicts {band: dB}. bpms: lijst met tempo's (mag leeg zijn).
    measured: {extra-key: lijst met waarden} voor de extra bereiken (zie EXTRAS); mag ontbreken.
    Een extra bereik komt alleen in het voorstel als minstens twee tracks een waarde hebben.
    Het bereik loopt van de laagste tot de hoogste gemeten waarde plus een marge. Met weinig
    tracks is de marge groter, omdat je dan minder zeker weet wat 'normaal' is voor het genre.
    """
    margin = 2.0 if len(balances) < 5 else 1.5
    # Een band kan nooit meer dan 0 dB van het totaal zijn, en onder -80 dB is het stilte
    bands = {
        key: (max(-80, math.floor(min(b[key] for b in balances) - margin)),
              min(0, math.ceil(max(b[key] for b in balances) + margin)))
        for key, _ in BAND_LABELS
    }
    if bpms:
        bpm = (max(40, math.floor(min(bpms)) - 2), min(220, math.ceil(max(bpms)) + 2))
    else:
        bpm = DEFAULT_REFERENCES[genre]["bpm"]
    extras = {}
    for extra in EXTRAS:
        values = [v for v in (measured or {}).get(extra["key"], []) if v is not None]
        if len(values) >= 2:
            proposal = _propose_extra(values, extra, few=len(balances) < 5)
            if proposal:
                extras[extra["key"]] = proposal
    return {"bands": bands, "bpm": bpm, "extras": extras}
