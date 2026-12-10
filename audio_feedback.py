"""Resultaten leesbaar maken: opmaak en mixtips (nieuwe regels voeg je toe in make_tips)."""


def fmt_time(seconds):
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


KINDS = ("mix", "master")
GENRES = ("house", "ukg")

# Eigen referentiewaarden per genre, in dB per band: "sub": (laagste, hoogste)
REFERENCES = {
    "house": {},
    "ukg": {},
}


BAND_LABELS = [
    ("sub", "Sub (20-60 Hz)"),
    ("bass", "Bas (60-120 Hz)"),
    ("low_mid", "Laag-mid (120-500 Hz)"),
    ("mid", "Midden (500 Hz-2 kHz)"),
    ("presence", "Presence (2-6 kHz)"),
    ("high", "Hoog (6-20 kHz)"),
]


def balance_rows(balance):
    """dB ten opzichte van het totaal; 0 dB = vol balkje, -40 dB = bijna leeg."""
    return [
        {"label": label, "db": round(balance[k], 1),
         "width": max(2, min(100, round((balance[k] + 40) / 40 * 100)))}
        for k, label in BAND_LABELS
    ]


def make_tips(r, kind="mix", genre="house"):
    """kind is "mix" of "master", genre is "house" of "ukg"."""
    tips = []

    # Clipping en headroom
    if r["clip_events"] > 10:
        tips.append({"warn": True, "title": "Je track clipt",
                     "text": f"Het signaal zit {r['clip_events']} keer tegen de limiet aan. "
                             "Zet de master-fader omlaag of haal volume van je luidste sporen af."})
    elif r["true_peak_db"] > -1:
        tips.append({"warn": True, "title": "Weinig headroom",
                     "text": f"Je true peak is {r['true_peak_db']:.1f} dB. Mik op ongeveer -3 tot -6 dB "
                             "als je nog gaat masteren, anders kan het bij omzetten naar MP3 gaan klippen."})
    else:
        tips.append({"warn": False, "title": "Goede headroom",
                     "text": f"Je true peak is {r['true_peak_db']:.1f} dB, dus je hebt ruimte over."})

    # Bas in mono (onder 120 Hz)
    lc = r.get("low_correlation")
    if lc is not None and lc < 0.8:
        tips.append({"warn": True, "title": "Je bas is niet mono",
                     "text": f"Links en rechts verschillen onder 120 Hz (correlatie {lc:.2f}). Op clubsystemen "
                             "en in mono kan je bas dunner worden of wegvallen. Zet bas en kick naar het midden, "
                             "bijvoorbeeld met een stereo-width-plugin op de bas."})
    elif lc is not None and lc >= 0.9:
        tips.append({"warn": False, "title": "Bas is mono",
                     "text": "Je laag staat stevig in het midden. Dat werkt goed op grote systemen."})

    # Dynamiek van de luide delen
    if r["plr_drop"] < 6:
        tips.append({"warn": True, "title": "Je mix is erg samengedrukt",
                     "text": f"In de luide delen zit maar {r['plr_drop']:.1f} dB tussen piek en gemiddeld volume. "
                             "Probeer minder compressie of limiting, zodat je kick weer klap krijgt."})

    # Loudness (informatief, de meeste beginners hebben nog niet gemasterd)
    tips.append({"warn": False, "title": "Loudness",
                 "text": f"Je hele track meet {r['lufs']:.1f} LUFS en de luide delen {r['lufs_drop']:.1f} LUFS. "
                         "Gemasterde tracks liggen vaak rond -14 tot -8 LUFS. Een mix die nog niet gemasterd is, "
                         "mag zachter zijn."})

    if not r["stereo"]:
        tips.append({"warn": True, "title": "Je bestand is mono",
                     "text": "Pan een paar sporen een stukje naar links of rechts."})
    return tips