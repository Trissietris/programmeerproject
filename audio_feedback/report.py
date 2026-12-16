"""Zet de metingen om in alles wat de resultatenpagina nodig heeft."""
from audio_references import get_reference
from audio_genres import GENRE_NAMES

from .balance import balance_rows
from .formatting import fmt_time
from .kind import KINDS, guess_kind
from .metrics import make_metrics, make_stats
from .summary import make_summary
from .tips import make_tips


def build_report(r, genre, filename, custom_references=None, max_minutes=10):
    """r: resultaat van audio_analysis.analyse(). custom_references: de eigen referenties van de bezoeker (of None).

    Geeft een dict met alles voor results.html.
    """
    ref = get_reference(genre, custom_references)

    # We raden of dit een mix of een master is; op de pagina kan de gebruiker wisselen.
    detected, kind_why = guess_kind(r)
    variants = {}
    for kind in KINDS:
        tips = make_tips(r, kind, genre, ref)
        variants[kind] = {"tips": tips, "summary": make_summary(tips, genre)}

    # Gegevens voor de grafieken op de tab "Grafieken en stats"
    charts = {
        "duration": r["duration"],
        "lufs": r["lufs"],
        "spectro": r["spectro"],
        "band_time": r["band_time"],
        "avg_spectrum": r["avg_spectrum"],
        "loudness": r["loudness_series"],
        "scope": r["scope"],
        "key": r["key"],
    }

    return {
        "filename": filename,
        "duration": fmt_time(r["duration"]),
        "truncated": r["truncated"],
        "max_minutes": max_minutes,
        "genre_name": GENRE_NAMES[genre],
        "variants": variants,
        "detected": detected,
        "kind_why": kind_why,
        "metrics": make_metrics(r, genre, ref),
        "balance": balance_rows(r["balance"], ref),
        "reference": ref,
        "peaks": r["peaks"],
        "wave_rms": r["wave_rms"],
        "curve": r["loudness_curve"],
        "stats": make_stats(r),
        "key": r["key"],
        "charts": charts,
    }
