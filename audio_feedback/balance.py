"""Frequentiebalans: waar staat elke band ten opzichte van het referentiebereik?"""
from audio_genres import BAND_LABELS


def pos(db):
    """dB (-40..0) naar procent breedte van een balk."""
    return max(0.0, min(100.0, (db + 40) / 40 * 100))


def band_status(balance, ref):
    """Per band: waar staat hij t.o.v. het referentiebereik? ref is een resultaat van get_reference."""
    ref = ref["bands"]
    out = []
    for key, label in BAND_LABELS:
        db = balance[key]
        lo, hi = ref[key]
        if db < lo:
            status, dev = "low", lo - db
        elif db > hi:
            status, dev = "high", db - hi
        else:
            status, dev = "ok", 0.0
        out.append({"key": key, "label": label, "db": db, "lo": lo, "hi": hi, "status": status, "dev": dev})
    return out


def balance_rows(balance, ref):
    """Rijen voor de grafiek van de frequentiebalans, inclusief het referentiebereik van het genre."""
    texts = {"low": "te zwak", "ok": "in balans", "high": "te sterk"}
    return [
        {
            "label": b["label"],
            "db": round(b["db"], 1),
            "width": max(2, round(pos(b["db"]))),
            "range_left": round(pos(b["lo"]), 1),
            "range_width": round(pos(b["hi"]) - pos(b["lo"]), 1),
            "status": b["status"],
            "status_text": texts[b["status"]],
        }
        for b in band_status(balance, ref)
    ]
