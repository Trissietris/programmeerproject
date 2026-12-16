"""Alle bevindingen over een track: elke controle zit in een eigen bestand.

Een nieuwe controle toevoegen? Schrijf een functie check_xxx(ctx) die een lijst tips teruggeeft
en zet hem in CHECKS. De volgorde bepaalt hoe tips van gelijk belang onder elkaar staan.
"""
from audio_genres import GENRE_NAMES
from audio_references import get_reference

from .common import LEVEL_ORDER, TipContext
from .frequency import check_frequency_balance
from .genre_tip import check_genre_tip
from .levels import check_dc_offset, check_headroom
from .loudness import check_dynamics, check_loudness, check_loudness_range
from .low_end import check_low_end
from .stereo import check_stereo
from .tempo import check_tempo

CHECKS = [
    check_headroom,
    check_loudness,
    check_dynamics,
    check_loudness_range,
    check_low_end,
    check_stereo,
    check_dc_offset,
    check_frequency_balance,
    check_tempo,
    check_genre_tip,
]


def make_tips(r, kind="mix", genre="house", ref=None):
    """Alle bevindingen, gesorteerd op belang. kind is "mix" of "master". ref: zie get_reference."""
    ctx = TipContext(r=r, kind=kind, genre=genre, name=GENRE_NAMES[genre], ref=ref or get_reference(genre))
    tips = []
    for check in CHECKS:
        tips.extend(check(ctx))
    return sorted(tips, key=lambda t: LEVEL_ORDER[t["level"]])
