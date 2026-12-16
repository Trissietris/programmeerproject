# Mixhulp

Upload een track, kies een genre en krijg tips voor je mix.

Starten: `pip install -r requirements.txt` en daarna `python app.py`.

## Waar staat wat?

| Ik wil... | Dan moet ik in... |
|---|---|
| een route of cookie aanpassen | `app.py` (alleen website) |
| een nieuwe meting toevoegen | `audio_analysis/` (zie hieronder) |
| een tip of adviestekst aanpassen | `audio_feedback/` (zie hieronder) |
| een genre toevoegen of de standaardwaarden aanpassen | `audio_genres.py` |
| eigen referenties (cookie, voorstel) aanpassen | `audio_references.py` en `audio_calibrate.py` |
| uploads of bestandstypes aanpassen | `audio_loader.py` |
| het aantal gelijktijdige analyses aanpassen | `audio_jobs.py` |
| een kleur of stijl aanpassen | `static/css/` |
| gedrag in de browser aanpassen | `static/js/` |

## Python

- `audio_analysis/` meet alleen. Geen advies, geen Flask.
  - `settings.py` alle drempels en vaste getallen
  - `loudness.py` volume, pieken, clipping
  - `stereo.py` stereobeeld en bas in mono
  - `spectrum.py` frequentiebalans en spectrogram
  - `music.py` tempo en toonsoort
  - `waveform.py` golfvorm
  - `pipeline.py` roept alles in volgorde aan (`analyse()`)
- `audio_feedback/` zet metingen om in advies. Geen audio, geen Flask.
  - `tips/` een bestand per onderwerp. Nieuwe controle? Schrijf `check_xxx(ctx)` en zet hem in `CHECKS` in `tips/__init__.py`.
  - `texts.py` de lange adviesteksten
  - `report.py` `build_report()`: alles wat de resultatenpagina nodig heeft

## Webpagina

- `templates/base.html` het gedeelde skelet. De andere pagina's vullen blokken in.
- `static/css/` `base.css` en `components.css` gelden overal, de rest hoort bij een pagina.
- `static/js/` per pagina een startbestand in `pages/`. `wave/` en `charts/` tekenen op canvas, `shared/` is gedeeld.
