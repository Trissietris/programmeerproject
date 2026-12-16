"""Mix of master: welke soorten oordeel er zijn, en welke het meest waarschijnlijk past."""

KINDS = ("mix", "master")


def guess_kind(r):
    """Raadt of de track een ongemasterde mix of een afgewerkte master is, op basis van de loudness.

    Een mix zit meestal ruim onder -12 LUFS; uitgebrachte tracks (zeker clubmuziek) zitten rond -9 tot -6.
    Geeft (kind, uitleg).
    """
    lufs = r["lufs"]
    if lufs > -11:
        return "master", f"Je track meet {lufs:.1f} LUFS. Dat is zo hard dat het waarschijnlijk al een gemasterde of gelimite track is."
    return "mix", f"Je track meet {lufs:.1f} LUFS. Dat is zacht genoeg voor een ongemasterde mix."
