"""Referentiebereiken afstellen op tracks die jij goed vindt klinken.

Gebruik:
    python calibrate.py map_met_referentietracks
    python calibrate.py map_met_referentietracks speed_garage

Het script analyseert alle audiobestanden in de map, toont de frequentiebalans per track en
print een blok dat je in audio_feedback.py kunt zetten bij DEFAULT_REFERENCES. Dat zijn de standaardwaarden
voor alle bezoekers van je site. Bezoekers kunnen ze zelf overschrijven via de pagina /calibrate. Gebruik minstens 5 tracks
per genre, het liefst commercieel uitgebrachte tracks (die zijn gemasterd, de balans klopt dus
voor een eindproduct).
"""
import os
import sys

import numpy as np

from audio_analysis import analyse
from audio_feedback import BAND_LABELS, GENRES
from audio_loader import ALLOWED

MARGIN_DB = 1.5  # extra ruimte rond de gemeten laagste en hoogste waarde


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    folder = sys.argv[1]
    genre = sys.argv[2] if len(sys.argv) > 2 else None
    if genre and genre not in GENRES:
        print(f"Onbekend genre '{genre}'. Kies uit: {', '.join(GENRES)}")
        return

    files = sorted(f for f in os.listdir(folder) if os.path.splitext(f)[1].lower() in ALLOWED)
    if not files:
        print("Geen audiobestanden gevonden.")
        return

    rows, bpms = [], []
    for f in files:
        print(f"Analyseren: {f}")
        r = analyse(os.path.join(folder, f))
        rows.append([r["balance"][k] for k, _ in BAND_LABELS])
        if r["bpm"]:
            bpms.append(r["bpm"])
    data = np.array(rows)

    print("\nBalans per track (dB):")
    print("  " + "  ".join(f"{k:>9}" for k, _ in BAND_LABELS))
    for f, row in zip(files, data):
        print("  " + "  ".join(f"{v:9.1f}" for v in row) + f"   {f}")

    print(f"\nVoorstel{' voor ' + genre if genre else ''} (laagste en hoogste waarde, plus {MARGIN_DB} dB marge):\n")
    bands = ", ".join(
        f'"{k}": ({np.floor(data[:, i].min() - MARGIN_DB):.0f}, {np.ceil(data[:, i].max() + MARGIN_DB):.0f})'
        for i, (k, _) in enumerate(BAND_LABELS)
    )
    bpm_range = f'({np.floor(min(bpms)) - 2:.0f}, {np.ceil(max(bpms)) + 2:.0f})' if bpms else "(..., ...)"
    print(f'    "{genre or "genre"}": {{\n        "bpm": {bpm_range},\n        "bands": {{{bands}}},\n    }},')


if __name__ == "__main__":
    main()