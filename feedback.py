"""De mixtips: hier voeg je nieuwe regels toe."""


def make_tips(r):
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

    # Dynamiek van de luide delen
    if r["plr"] < 6:
        tips.append({"warn": True, "title": "Je mix is erg samengedrukt",
                     "text": f"In de luide delen zit maar {r['plr']:.1f} dB tussen piek en gemiddeld volume. "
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