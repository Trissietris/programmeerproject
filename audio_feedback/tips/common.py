"""Wat alle tip-controles delen."""
from dataclasses import dataclass

LEVEL_ORDER = {"crit": 0, "warn": 1, "info": 2, "good": 3}


@dataclass
class TipContext:
    """Alles wat een controle nodig heeft om te oordelen."""
    r: dict        # de metingen uit audio_analysis.analyse()
    kind: str      # "mix" of "master"
    genre: str     # genre-id, bijv. "house"
    name: str      # leesbare genrenaam
    ref: dict      # referentiebereik, zie audio_references.get_reference()


def tip(level, area, title, text, fix=None):
    """level: crit (oplossen), warn (aanpakken), info (let op), good (in orde)."""
    return {"level": level, "area": area, "title": title, "text": text, "fix": fix}
