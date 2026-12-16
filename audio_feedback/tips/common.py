"""Wat alle tip-controles delen."""
from dataclasses import dataclass

from audio_references import EXTRA_KEYS

LEVEL_ORDER = {"crit": 0, "warn": 1, "info": 2, "good": 3}


@dataclass
class TipContext:
    """Alles wat een controle nodig heeft om te oordelen."""
    r: dict        # de metingen uit audio_analysis.analyse()
    kind: str      # "mix" of "master"
    genre: str     # genre-id, bijv. "house"
    name: str      # leesbare genrenaam
    ref: dict      # referentiebereik, zie audio_references.get_reference()


def ref_range(ctx, key):
    """(laag, hoog) uit de referenties voor een extra meting (zie EXTRAS), of None.

    None als er geen bereik is (geen eigen referenties of niet gemeten), of als het bereik alleen voor
    masters geldt en de track als mix wordt beoordeeld. De tip gebruikt dan zijn vaste grenzen.
    """
    rng = ctx.ref.get("extras", {}).get(key)
    if rng is None or (EXTRA_KEYS[key]["master_only"] and ctx.kind != "master"):
        return None
    return rng


def tip(level, area, title, text, fix=None):
    """level: crit (oplossen), warn (aanpakken), info (let op), good (in orde)."""
    return {"level": level, "area": area, "title": title, "text": text, "fix": fix}
