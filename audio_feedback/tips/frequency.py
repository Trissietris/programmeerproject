"""Frequentiebalans ten opzichte van het genre."""
from ..balance import band_status
from ..texts import BAND_ADVICE
from .common import tip


def check_frequency_balance(ctx):
    """Frequentiebalans ten opzichte van het referentiebereik van het genre."""
    r, name, ref = ctx.r, ctx.name, ctx.ref
    tips = []
    bands = band_status(r["balance"], ref)
    off = sorted((b for b in bands if b["status"] != "ok"), key=lambda b: -b["dev"])
    for b in off[:3]:
        title, text, fix = BAND_ADVICE[(b["key"], b["status"])]
        level = "warn" if b["dev"] > 3 else "info"
        measured = (f" Gemeten: {b['db']:.1f} dB; voor {name} verwacht ik tussen {b['lo']} en {b['hi']} dB.")
        tips.append(tip(level, "Frequentiebalans", title, text + measured, fix))
    if not off:
        tips.append(tip(
            "good", "Frequentiebalans", f"Frequentiebalans past bij {name}",
            f"Alle zes de banden liggen binnen het referentiebereik voor {name}. Je opbouw van laag naar hoog is evenwichtig."))
    return tips
