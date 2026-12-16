"""Signaalniveaus: headroom, clipping en DC-offset."""
from .common import tip


def check_headroom(ctx):
    """Headroom en clipping."""
    r, kind = ctx.r, ctx.kind
    tips = []
    tp = r["true_peak_db"]
    clip_limit = 10 if kind == "mix" else 200
    if r["clip_events"] > clip_limit:
        tips.append(tip(
            "crit", "Headroom", "Digitale clipping in je track",
            f"Ik tel {r['clip_events']} clip-events: reeksen van minstens drie opeenvolgende samples die "
            f"tegen 0 dBFS aanzitten ({r['clip_percent']:.3f}% van het bestand). Dat klinkt als hard, schurend "
            "vervormen op kicks en snares en is achteraf niet te herstellen.",
            "Zet de master-fader omlaag tot je pieken rond -6 dB zitten en haal eerst volume van je luidste sporen af. "
            "Staat er een limiter of saturator op je master? Zet die dan uit tijdens het mixen."))
    elif kind == "mix" and tp > -1:
        tips.append(tip(
            "warn", "Headroom", "Te weinig headroom",
            f"Je true peak is {tp:.1f} dBTP. Dat is de piek na oversampling, zoals een DA-converter of MP3-encoder hem zou zien. "
            "Zo hoog laat het geen ruimte voor mastering en kan het bij omzetten naar MP3 of streaming gaan vervormen.",
            "Mik bij een mix op -6 tot -3 dBTP. Zet de master-fader omlaag in plaats van je sporen een voor een aan te passen."))
    elif kind == "master" and tp > -0.3:
        tips.append(tip(
            "warn", "Headroom", "True peak te hoog voor distributie",
            f"Je true peak is {tp:.1f} dBTP. Streamingdiensten en MP3-conversie kunnen daar inter-sample clipping van krijgen. "
            "Veel uitgebrachte tracks doen dit toch; bij een MP3-bestand komt het ook door de codec zelf.",
            "Zet de ceiling van je limiter op -1 dBTP. Upload voor de meest betrouwbare meting een WAV-bounce in plaats van een MP3."))
    else:
        tips.append(tip(
            "good", "Headroom", "Genoeg headroom",
            f"Je true peak is {tp:.1f} dBTP en er is geen hoorbare clipping gevonden. Dat geeft ruimte om te masteren of te converteren."))
    return tips


def check_dc_offset(ctx):
    """DC-offset in het bestand."""
    r = ctx.r
    tips = []
    if r.get("dc_offset", 0) > 0.01:
        tips.append(tip(
            "warn", "Technisch", "DC-offset in je bestand",
            f"Het gemiddelde van je signaal ligt niet op nul ({r['dc_offset']:.3f}). Dat kost headroom en kan klikken veroorzaken bij knippen of crossfades.",
            "Zet een high-pass (rond 20 Hz) op de master of op de bron die de offset veroorzaakt."))
    return tips
