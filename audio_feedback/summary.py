"""Eindoordeel boven aan de resultatenpagina."""
from audio_genres import GENRE_NAMES


def _plural(n, one, many):
    return f"{n} {one if n == 1 else many}"


def make_summary(tips, genre):
    """Eindoordeel: status, kopregel en toelichting."""
    name = GENRE_NAMES[genre]
    crit = sum(t["level"] == "crit" for t in tips)
    warn = sum(t["level"] == "warn" for t in tips)
    good = sum(t["level"] == "good" for t in tips)
    counts = {"crit": crit, "warn": warn, "good": good}
    if crit:
        return {"status": "crit", "headline": "Eerst dit oplossen",
                "text": f"Voor {name} vind ik {_plural(crit, 'serieus probleem', 'serieuze problemen')} en "
                        f"{_plural(warn, 'punt', 'punten')} om aan te scherpen. Pak de rode punten als eerste aan.",
                "counts": counts}
    if warn:
        return {"status": "warn", "headline": "Bijna klaar",
                "text": f"Geen grote problemen, wel {_plural(warn, 'punt', 'punten')} waarmee je mix voor {name} nog beter wordt.",
                "counts": counts}
    return {"status": "good", "headline": "Technisch in orde",
            "text": f"Ik vind geen problemen in je mix voor {name}. De metingen liggen binnen wat gangbaar is.",
            "counts": counts}
