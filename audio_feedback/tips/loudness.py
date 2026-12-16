"""Loudness, dynamiek en loudness-verloop."""
from .common import tip


def check_loudness(ctx):
    """Loudness. Een mix wordt anders beoordeeld dan een master."""
    r, kind = ctx.r, ctx.kind
    tips = []
    lufs, drop = r["lufs"], r["lufs_drop"]
    if kind == "mix":
        if lufs > -10:
            tips.append(tip(
                "warn", "Loudness", "Je mix is al erg hard",
                f"Je track meet {lufs:.1f} LUFS (luide delen {drop:.1f}). Voor een mix is dat hoog. Het wijst op een limiter op je master, "
                "waardoor je mastering geen ruimte meer heeft.",
                "Haal de limiter van je master en zet de fader omlaag. Mik op -18 tot -12 LUFS voor je mastering."))
        elif lufs < -24:
            tips.append(tip(
                "info", "Loudness", "Je mix is erg zacht",
                f"Je track meet {lufs:.1f} LUFS. Dat is geen fout, maar je hebt waarschijnlijk te zacht opgenomen of te veel headroom laten liggen.",
                "Zet je kanalen rond -18 dBFS gemiddeld (gain staging), dan hoef je minder te compenseren op de master."))
        else:
            tips.append(tip(
                "good", "Loudness", "Loudness past bij een mix",
                f"Je hele track meet {lufs:.1f} LUFS en de luide delen {drop:.1f} LUFS. Dat laat een masteringstap ruimte om te werken."))
    else:
        stream = max(0, lufs + 14)
        if lufs > -5:
            tips.append(tip(
                "warn", "Loudness", "Master is extreem luid",
                f"Je track meet {lufs:.1f} LUFS. Boven -5 LUFS is er vrijwel geen dynamiek meer over en pakt de limiter je kicks weg.",
                "Zet je limiter zachter. Een clubmaster zit meestal rond -9 tot -6 LUFS."))
        elif lufs < -16:
            tips.append(tip(
                "info", "Loudness", "Master is zacht",
                f"Je track meet {lufs:.1f} LUFS, wat zachter is dan de meeste uitgebrachte tracks. Een DJ moet dan veel gain geven.",
                "Verhoog de input van je limiter tot je rond -9 LUFS komt, zonder dat de kick wegvalt."))
        else:
            context = (f" Streamingdiensten (rond -14 LUFS) zetten een track als deze zo'n {stream:.0f} dB zachter."
                       if stream >= 1 else "")
            tips.append(tip(
                "good", "Loudness", "Loudness is gangbaar voor een master",
                f"Je track meet {lufs:.1f} LUFS. Voor clubmuziek is -9 tot -6 LUFS gebruikelijk.{context}"))
    return tips


def check_dynamics(ctx):
    """Dynamiek: het verschil tussen piek en gemiddeld volume (PLR)."""
    r, kind, name = ctx.r, ctx.kind, ctx.name
    tips = []
    plr = r["plr_drop"]
    plr_crit, plr_warn = (6, 8) if kind == "mix" else (0, 5)
    if plr < plr_crit:
        tips.append(tip(
            "crit", "Dynamiek", "Je mix is flink samengedrukt",
            f"In de luide delen zit maar {plr:.1f} dB tussen piek en gemiddeld volume (PLR). Dat is zo laag dat kicks en snares geen klap meer hebben "
            "en de track plat klinkt.",
            "Haal compressie en limiting van de master en bussen af of zet ze zachter. Laat de pieken van je kick boven de rest uitsteken."))
    elif plr < plr_warn:
        tips.append(tip(
            "warn", "Dynamiek", "Weinig dynamiek",
            f"In de luide delen zit {plr:.1f} dB tussen piek en gemiddeld volume (PLR). Dat is aan de lage kant voor {name}.",
            "Check of je compressors op de drumbus en master niet te veel doen. Parallelle compressie geeft vaak meer dichtheid met behoud van pieken."))
    else:
        tips.append(tip(
            "good", "Dynamiek", "Dynamiek is gezond",
            f"Het verschil tussen piek en gemiddeld volume in de luide delen is {plr:.1f} dB (PLR). Je kick houdt zijn klap."))
    return tips


def check_loudness_range(ctx):
    """Loudness-verloop: genoeg contrast tussen rustige en luide delen?"""
    r = ctx.r
    tips = []
    lra = r.get("lra")
    if lra is not None:
        if lra < 2:
            tips.append(tip(
                "info", "Arrangement", "Weinig loudness-verloop",
                f"Je loudness range is {lra:.1f} LU: drops, opbouw en breakdowns klinken even hard. Dat maakt een track vlak en vermoeiend.",
                "Maak je breakdown zachter of dunner en laat de drop echt harder binnenkomen. Contrast maakt de drop krachtiger."))
        elif lra > 8:
            tips.append(tip(
                "info", "Arrangement", "Grote loudness-sprongen",
                f"Je loudness range is {lra:.1f} LU, wat veel is. Voor DJ-gebruik kan het verschil tussen rustige en luide delen te groot zijn.",
                "Controleer of je intro en outro niet veel zachter zijn dan de drops, zodat de track goed mixbaar blijft."))
        else:
            tips.append(tip(
                "good", "Arrangement", "Goed loudness-verloop",
                f"Je loudness range is {lra:.1f} LU: genoeg contrast tussen rustige en luide delen zonder grote sprongen."))
    return tips
