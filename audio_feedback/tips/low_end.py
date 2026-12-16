"""De bas: staat die in het midden?"""
from .common import tip


def check_low_end(ctx):
    """Staat de bas (onder 120 Hz) in het midden en in mono?"""
    r = ctx.r
    tips = []
    lc, ld = r.get("low_correlation"), r.get("low_lr_diff_db")
    if lc is not None:
        if lc < 0.5:
            tips.append(tip(
                "crit", "Bas", "Je bas is niet mono",
                f"Onder 120 Hz is de correlatie tussen links en rechts {lc:.2f} (1.0 is identiek). Clubsystemen tellen de bas bij elkaar op tot mono; "
                "bij zo'n lage waarde dooft een groot deel van je kick en bas uit.",
                "Zet bas en kick op mono, bijvoorbeeld met 'Bass Mono' in Utility (Ableton) of een stereo-width-plugin op 0% voor de laagste band. "
                "Haal ook chorus, unison of reverb van je sub af."))
        elif lc < 0.8:
            tips.append(tip(
                "warn", "Bas", "Bas is niet helemaal mono",
                f"Onder 120 Hz is de correlatie tussen links en rechts {lc:.2f}. Op clubsystemen en in mono kan je bas dunner worden.",
                "Zet bas en kick naar het midden. Als je een stereo bas wilt, laat dan alleen het gedeelte boven 120 Hz breder staan."))
        elif lc >= 0.9:
            tips.append(tip(
                "good", "Bas", "Bas is mono",
                f"Je laag staat stevig in het midden (correlatie {lc:.2f}). Dat werkt goed op grote systemen."))
        if ld is not None and abs(ld) > 1:
            kant = "links" if ld > 0 else "rechts"
            tips.append(tip(
                "warn", "Bas", f"Bas leunt naar {kant}",
                f"Het laag is {abs(ld):.1f} dB luider aan de {kant}e kant. Op een stereo systeem klinkt de bas dan niet gecentreerd.",
                "Check de panning van kick, bas en sub en zet ze op het midden."))
    return tips
