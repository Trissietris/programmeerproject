"""De mixtips: hier voeg je nieuwe regels toe."""


def make_tips(r):
    tips = []
    if r["peak_db"] > -0.1:
        tips.append({"warn": True, "title": "Je track clipt",
                     "text": "De piek zit op 0 dB. Zet de master-fader omlaag."})
    elif r["peak_db"] > -1:
        tips.append({"warn": True, "title": "Weinig headroom",
                     "text": "Mik op ongeveer -3 tot -6 dB voor mastering."})
    else:
        tips.append({"warn": False, "title": "Goede headroom",
                     "text": "Je piek heeft genoeg ruimte."})

    if r["balance"]["low"] > 0.8:
        tips.append({"warn": True, "title": "Veel laag",
                     "text": "De bas en kick domineren. Probeer een high-pass op sporen die geen laag nodig hebben."})
    if not r["stereo"]:
        tips.append({"warn": True, "title": "Je bestand is mono",
                     "text": "Pan een paar sporen een stukje naar links of rechts."})
    return tips