"""Tempo ten opzichte van het genre."""
from .common import tip


def check_tempo(ctx):
    """Tempo ten opzichte van wat bij het genre past."""
    r, name, ref = ctx.r, ctx.name, ctx.ref
    tips = []
    bpm = r.get("bpm")
    if bpm is not None:
        lo, hi = ref["bpm"]
        if bpm < lo - 2 or bpm > hi + 2:
            tips.append(tip(
                "info", "Tempo", f"Tempo wijkt af van {name}",
                f"Ik schat je tempo op ongeveer {bpm:.0f} BPM. {name} ligt meestal tussen {lo} en {hi} BPM. "
                "Een tempo daarbuiten is geen fout, maar het wijkt af van wat DJ's en dansvloeren van dit genre gewend zijn.",
                "Controleer het tempo in je DAW. Klopt het niet met mijn schatting, dan kan het zijn dat mijn meting niet goed werkte bij een ritme met veel syncopen."))
        else:
            tips.append(tip(
                "good", "Tempo", f"Tempo past bij {name}",
                f"Ik schat je tempo op ongeveer {bpm:.0f} BPM, wat past bij {name} ({lo}-{hi} BPM)."))
    return tips
