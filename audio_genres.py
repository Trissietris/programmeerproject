"""
De genres van de site, hun standaardreferenties en de namen van de frequentiebanden.

Alleen data, geen logica. Een nieuw genre toevoegen? Zet het in GENRE_INFO en in DEFAULT_REFERENCES.
"""

# Genres die op de voorpagina getoond worden. Nieuw genre? Voeg het hier toe en in DEFAULT_REFERENCES.
GENRE_INFO = [
    {"id": "house", "name": "House", "desc": "Strakke 4/4 kick, groove en bas. Rond 120-128 BPM."},
    {"id": "ukg", "name": "UKG", "desc": "UK Garage met 2-step ritme en geshuffelde drums. Rond 130-135 BPM."},
    {"id": "speed_garage", "name": "Speed Garage", "desc": "4/4 kick met zware, rollende sub-bas. Rond 130-136 BPM."},
]
GENRES = tuple(g["id"] for g in GENRE_INFO)
GENRE_NAMES = {g["id"]: g["name"] for g in GENRE_INFO}

# Standaardreferenties per genre, gebruikt zolang een bezoeker geen eigen referenties heeft ingesteld.
#   "bpm":   (laagste, hoogste) tempo dat bij het genre past
#   "bands": (laagste, hoogste) energie per band in dB t.o.v. het totaal, gemeten op de luide delen.
#   "extras" (optioneel): bereiken voor stereobreedte, loudness range, loudness en PLR (zie EXTRAS in
#            audio_references.py). Zonder extras gebruiken die tips hun vaste grenzen.
# LET OP: dit zijn startwaarden op basis van richtlijnen voor clubmuziek. Stel ze als eigenaar van de site
# beter af met audio_calibrate.py op een map met goede referentietracks.
DEFAULT_REFERENCES = {
    "house": {
        "bpm": (118, 130),
        "bands": {
            "sub": (-9, -3), "bass": (-8, -3), "low_mid": (-12, -5),
            "mid": (-18, -8), "presence": (-24, -12), "high": (-32, -16),
        },
    },
    "ukg": {
        "bpm": (128, 138),
        "bands": {
            "sub": (-12, -5), "bass": (-8, -3), "low_mid": (-11, -5),
            "mid": (-17, -8), "presence": (-23, -11), "high": (-30, -15),
        },
    },
    "speed_garage": {
        "bpm": (128, 138),
        "bands": {
            "sub": (-8, -3), "bass": (-7, -2), "low_mid": (-12, -5),
            "mid": (-18, -9), "presence": (-24, -13), "high": (-32, -17),
        },
    },
}

# De zes frequentiebanden (zie BANDS in audio_analysis) met hun leesbare naam
BAND_LABELS = [
    ("sub", "Sub (20-60 Hz)"),
    ("bass", "Bas (60-120 Hz)"),
    ("low_mid", "Laag-mid (120-500 Hz)"),
    ("mid", "Midden (500 Hz-2 kHz)"),
    ("presence", "Presence (2-6 kHz)"),
    ("high", "Hoog (6-20 kHz)"),
]

# Korte namen voor in tabellen
BAND_SHORT = {"sub": "Sub", "bass": "Bas", "low_mid": "Laag-mid", "mid": "Midden", "presence": "Presence", "high": "Hoog"}
