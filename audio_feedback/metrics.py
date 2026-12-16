"""De kaartjes met kernmetingen en statistieken."""
from audio_references import get_reference

from .formatting import fmt_time


def make_metrics(r, genre, ref=None):
    """Kernmetingen voor het overzicht bovenaan."""
    ref = ref or get_reference(genre)
    lo, hi = ref["bpm"]
    extras = ref.get("extras", {})      # bereiken uit je eigen referenties (zie EXTRAS in audio_references.py)
    lc = r.get("low_correlation")
    width = r.get("width_db")
    lra = r.get("lra")
    bpm = r.get("bpm")
    return [
        {"label": "Loudness", "value": f"{r['lufs']:.1f}", "unit": "LUFS", "hint": f"luide delen {r['lufs_drop']:.1f}"},
        {"label": "True peak", "value": f"{r['true_peak_db']:.1f}", "unit": "dBTP", "hint": "hoogste piek"},
        {"label": "Dynamiek (PLR)", "value": f"{r['plr_drop']:.1f}", "unit": "dB", "hint": "piek t.o.v. gemiddeld"},
        {"label": "Loudness range", "value": f"{lra:.1f}" if lra is not None else "-", "unit": "LU", "hint": f"referentie {extras['lra'][0]:g}-{extras['lra'][1]:g}" if "lra" in extras else "contrast in je track"},
        {"label": "Tempo", "value": f"{bpm:.0f}" if bpm is not None else "-", "unit": "BPM", "hint": f"genre {lo}-{hi}"},
        {"label": "Bas in mono", "value": f"{lc:.2f}" if lc is not None else "-", "unit": "", "hint": "1.00 is mono"},
        {"label": "Mono-verlies", "value": f"{abs(r.get('mono_loss_db', 0.0)):.1f}" if r["stereo"] else "-", "unit": "dB", "hint": "bij optellen L+R"},
        {"label": "Stereobreedte", "value": f"{abs(width):.1f}" if width is not None else "-", "unit": "dB", "hint": f"referentie {abs(extras['width'][1]):g}-{abs(extras['width'][0]):g}" if "width" in extras else "zij onder midden"},
    ]


def make_stats(r):
    """Extra statistieken voor de tab met grafieken."""
    st = r["stats"]
    key = r.get("key")
    if key:
        if key["confidence"] >= 0.7:
            zeker = "redelijk zeker"
        elif key["confidence"] >= 0.5:
            zeker = "onzeker"
        else:
            zeker = "erg onzeker"
        key_card = {"label": "Toonsoort (schatting)", "value": key["name"], "unit": "", "hint": f"Camelot {key['camelot']} · {zeker}"}
    else:
        key_card = {"label": "Toonsoort (schatting)", "value": "-", "unit": "", "hint": "niet te bepalen"}

    low_share = sum(10 ** (r["balance"][b] / 10) for b in ("sub", "bass")) * 100
    loudest = st.get("loudest_s")
    ch = "stereo" if st["channels"] == 2 else "mono" if st["channels"] == 1 else f"{st['channels']} kanalen"
    return [
        key_card,
        {"label": "Energie onder 120 Hz", "value": f"{low_share:.0f}", "unit": "%", "hint": "aandeel van het totaal"},
        {"label": "Helderheid", "value": f"{st['centroid_hz'] / 1000:.1f}", "unit": "kHz", "hint": "gemiddelde frequentie"},
        {"label": "Ritmische drukte", "value": f"{st['onsets_per_s']:.1f}", "unit": "per sec", "hint": "aanslagen"},
        {"label": "Luidste moment", "value": fmt_time(loudest) if loudest is not None else "-", "unit": "", "hint": "hoogste loudness"},
        {"label": "Stilte begin / eind", "value": f"{st['intro_silence_s']:.1f} / {st['outro_silence_s']:.1f}", "unit": "s", "hint": "onder -60 dB"},
        {"label": "Bestand", "value": f"{st['sample_rate'] / 1000:g}", "unit": "kHz", "hint": ch},
    ]
