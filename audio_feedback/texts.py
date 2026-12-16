"""Lange adviesteksten. Alleen tekst, geen logica: hier pas je de formuleringen aan."""

# Advies per band: (titel, uitleg, oplossing)
BAND_ADVICE = {
    ("sub", "low"): (
        "Sub-bas is te zwak",
        "Onder 60 Hz zit relatief weinig energie. Op een clubsysteem mist je track dan de zware onderkant die het genre draagt.",
        "Leg een sinus of een lage bas-laag onder je kick, of gebruik een sub-oscillator. Controleer ook of je high-pass-filters niet te hoog staan (rond 30 Hz is genoeg).",
    ),
    ("sub", "high"): (
        "Sub-bas is te sterk",
        "Er zit relatief veel energie onder 60 Hz. Dat eet headroom op, laat je mix op kleine speakers dun klinken en maakt je limiter later harder aan het werk.",
        "Haal 2-3 dB uit de sub, of high-pass je kick en bas rond 30 Hz. Laat kick en bas niet allebei de sub vullen: kies er één die de allerlaagste noten speelt.",
    ),
    ("bass", "low"): (
        "Bas mist body",
        "Het gebied tussen 60 en 120 Hz is zwak. Dat is waar kick en bas hun 'punch' halen en waar de groove voelbaar wordt.",
        "Boost de bas licht rond 80-100 Hz, of voeg harmonischen toe met saturatie, zodat de bas ook op kleine speakers hoorbaar is.",
    ),
    ("bass", "high"): (
        "Bas is te dominant",
        "Er zit veel energie tussen 60 en 120 Hz. Dat maakt de mix zwaar en dof, en kick en bas gaan elkaar in de weg zitten.",
        "Snij 2-3 dB bij rond 80-100 Hz in de bas, of gebruik sidechain-compressie van de kick op de bas, zodat de kick ruimte krijgt.",
    ),
    ("low_mid", "low"): (
        "Laag-mid is erg leeg",
        "Tussen 120 en 500 Hz is weinig energie. Je mix kan daardoor hol klinken, met een gat tussen bas en de rest.",
        "Check of je overal een high-pass op hebt staan en of die niet te hoog zit. Een warme laag (synth, vocal, piano) rond 200-300 Hz vult het gat.",
    ),
    ("low_mid", "high"): (
        "Laag-mid is modderig",
        "Er is veel energie tussen 120 en 500 Hz. Dit is het gebied waar mixen het snelst troebel worden, omdat bijna elk instrument hier iets doet.",
        "High-pass alles wat geen laag nodig heeft (hats, percussie, pads, vocals) en snij 2-4 dB rond 250-350 Hz uit sporen die het sterkst opstapelen.",
    ),
    ("mid", "low"): (
        "Midden is terughoudend",
        "Tussen 500 Hz en 2 kHz is relatief weinig energie. Leads, vocals en chops komen dan niet naar voren.",
        "Boost je belangrijkste melodie- of vocalspoor licht rond 1 kHz, of verhoog hun volume ten opzichte van de drums.",
    ),
    ("mid", "high"): (
        "Midden is te prominent",
        "Er is veel energie tussen 500 Hz en 2 kHz. De mix klinkt dan nasaal of 'blikkerig' en wordt snel vermoeiend.",
        "Zoek met een smalle EQ-boost welke frequentie schreeuwt (meestal rond 800 Hz-1,5 kHz) en haal daar 2-3 dB weg bij de sporen die er het meest in zitten.",
    ),
    ("presence", "low"): (
        "Presence ontbreekt",
        "Tussen 2 en 6 kHz zit weinig energie. Dit gebied geeft definitie aan snares, claps, vocals en de aanzet van synths.",
        "Een lichte boost van 1-2 dB rond 3-5 kHz op je drums en leads, of wat saturatie op de claps, brengt ze naar voren.",
    ),
    ("presence", "high"): (
        "Presence is scherp",
        "Er zit veel energie tussen 2 en 6 kHz. Dat klinkt hard en fel, zeker op een groot systeem, en maakt luisteren vermoeiend.",
        "Haal 1-3 dB weg rond 3-5 kHz op claps, hats en leads. Soms helpt een de-esser of dynamische EQ bij vocals.",
    ),
    ("high", "low"): (
        "Hoog klinkt dof",
        "Boven 6 kHz is weinig energie. Hats, shakers en ademruimte ontbreken, waardoor de mix dof klinkt.",
        "Een zachte high-shelf van 1-3 dB rond 8-10 kHz, of vervang hats door heldere samples, brengt de lucht terug.",
    ),
    ("high", "high"): (
        "Hoog is te fel",
        "Boven 6 kHz zit relatief veel energie. Hats en ruis steken dan te veel uit en de mix klinkt scherp.",
        "Verlaag het volume van de hats, of gebruik een zachte low-pass of high-shelf op sporen die veel ruis bevatten.",
    ),
}

# Genre-specifieke tip als afsluiter (niet meetbaar, wel nuttig om mee te nemen)
GENRE_TIPS = {
    "house": ("Check je kick-bas samenspel",
              "In house draait alles om de groove tussen kick en bas. Zorg dat de bas pas klinkt als de kick weg is (sidechain) en dat ze niet allebei dezelfde noot in de sub spelen.",
              "Sidechain de bas op de kick met een snelle release (ca. 100-150 ms), en luister of de groove meebeweegt."),
    "ukg": ("Houd je drums luchtig",
            "UK Garage leeft van swing en lucht tussen de slagen. Een te volle mix haalt het shuffle-gevoel weg.",
            "Gebruik swing op je hats en ghost-snares, en laat ruimte rond de kick. Check of je vocal-chops niet met de hats vechten rond 3-6 kHz."),
    "speed_garage": ("Laat de sub rollen",
                     "Speed garage draait om een zware, rollende bas die de dansvloer vult. Die bas is vaak ook de melodie.",
                     "Controleer of je bas lang genoeg uitklinkt en of hij op een klein systeem nog hoorbaar blijft via harmonischen (saturatie rond 150-300 Hz)."),
}
