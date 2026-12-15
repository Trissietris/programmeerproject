"""Resultaten leesbaar maken: opmaak, genre-referenties en de bevindingen van de analyse.

Nieuwe regel toevoegen? Zet hem in make_tips.

Referenties: DEFAULT_REFERENCES geldt voor iedereen. Een bezoeker kan via /calibrate zijn eigen referenties
instellen; die staan alleen in een cookie in zijn eigen browser (zie encode_references en decode_references).
"""
import base64
import json
import math
from datetime import date


def fmt_time(seconds):
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


KINDS = ("mix", "master")

# Genres die op de voorpagina getoond worden. Nieuw genre? Voeg het hier toe en in REFERENCES.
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
# LET OP: dit zijn startwaarden op basis van richtlijnen voor clubmuziek. Stel ze als eigenaar van de site
# beter af met calibrate.py op een map met goede referentietracks.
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

# --- Eigen referenties per bezoeker: staan in een cookie, nooit op de server ---

COOKIE_NAME = "mixhulp_refs"
COOKIE_MAX_AGE = 365 * 24 * 3600     # een jaar
COOKIE_MAX_CHARS = 4000              # cookies zijn max. ca. 4 KB; langer negeren we


def _valid_custom(entry):
    """Is dit een bruikbare eigen referentie? Streng, want de waarde komt uit een cookie en kan van alles zijn."""
    try:
        lo, hi = entry["bpm"]
        if not (40 <= lo < hi <= 220):
            return False
        for key, _ in BAND_LABELS:
            lo, hi = entry["bands"][key]
            if not (-80 <= lo < hi <= 0):
                return False
        return True
    except (KeyError, TypeError, ValueError):
        return False


def decode_references(raw):
    """Cookie-tekst naar {genre: entry}. Wat niet klopt wordt genegeerd; nooit een fout."""
    if not raw or len(raw) > COOKIE_MAX_CHARS:
        return {}
    try:
        data = json.loads(base64.urlsafe_b64decode(raw.encode("ascii") + b"=" * (-len(raw) % 4)))
    except (ValueError, UnicodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {g: e for g, e in data.items() if g in GENRES and isinstance(e, dict) and _valid_custom(e)}


def encode_references(custom):
    """{genre: entry} naar cookie-tekst (compacte JSON, base64)."""
    text = json.dumps(custom, separators=(",", ":"))
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=")


def get_reference(genre, custom=None):
    """Referentie voor een genre: de eigen referentie van de bezoeker als die er is, anders de standaard.

    custom is wat decode_references teruggaf. Geeft {"bpm", "bands", "custom", "n", "updated"}.
    """
    entry = (custom or {}).get(genre)
    if entry and _valid_custom(entry):
        return {
            "bpm": tuple(entry["bpm"]),
            "bands": {k: tuple(v) for k, v in entry["bands"].items()},
            "custom": True,
            "n": entry.get("n"),
            "updated": entry.get("updated"),
        }
    base = DEFAULT_REFERENCES[genre]
    return {"bpm": base["bpm"], "bands": base["bands"], "custom": False, "n": None, "updated": None}


def with_reference(custom, genre, bpm, bands, n):
    """Nieuwe versie van de eigen referenties met dit genre toegevoegd of vervangen."""
    out = dict(custom or {})
    out[genre] = {
        "bpm": list(bpm),
        "bands": {k: list(v) for k, v in bands.items()},
        "n": int(n),
        "updated": date.today().isoformat(),
    }
    return out


def without_reference(custom, genre):
    return {g: e for g, e in (custom or {}).items() if g != genre}


def propose_reference(balances, bpms, genre):
    """Voorstel voor referentiebereiken uit een lijst referentietracks.

    balances: lijst met dicts {band: dB}. bpms: lijst met tempo's (mag leeg zijn).
    Het bereik loopt van de laagste tot de hoogste gemeten waarde plus een marge. Met weinig
    tracks is de marge groter, omdat je dan minder zeker weet wat 'normaal' is voor het genre.
    """
    margin = 2.0 if len(balances) < 5 else 1.5
    # Een band kan nooit meer dan 0 dB van het totaal zijn, en onder -80 dB is het stilte
    bands = {
        key: (max(-80, math.floor(min(b[key] for b in balances) - margin)),
              min(0, math.ceil(max(b[key] for b in balances) + margin)))
        for key, _ in BAND_LABELS
    }
    if bpms:
        bpm = (max(40, math.floor(min(bpms)) - 2), min(220, math.ceil(max(bpms)) + 2))
    else:
        bpm = DEFAULT_REFERENCES[genre]["bpm"]
    return {"bands": bands, "bpm": bpm}


BAND_LABELS = [
    ("sub", "Sub (20-60 Hz)"),
    ("bass", "Bas (60-120 Hz)"),
    ("low_mid", "Laag-mid (120-500 Hz)"),
    ("mid", "Midden (500 Hz-2 kHz)"),
    ("presence", "Presence (2-6 kHz)"),
    ("high", "Hoog (6-20 kHz)"),
]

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

LEVEL_ORDER = {"crit": 0, "warn": 1, "info": 2, "good": 3}


def pos(db):
    """dB (-40..0) naar procent breedte van een balk."""
    return max(0.0, min(100.0, (db + 40) / 40 * 100))


def band_status(balance, ref):
    """Per band: waar staat hij t.o.v. het referentiebereik? ref is een resultaat van get_reference."""
    ref = ref["bands"]
    out = []
    for key, label in BAND_LABELS:
        db = balance[key]
        lo, hi = ref[key]
        if db < lo:
            status, dev = "low", lo - db
        elif db > hi:
            status, dev = "high", db - hi
        else:
            status, dev = "ok", 0.0
        out.append({"key": key, "label": label, "db": db, "lo": lo, "hi": hi, "status": status, "dev": dev})
    return out


def balance_rows(balance, ref):
    """Rijen voor de grafiek van de frequentiebalans, inclusief het referentiebereik van het genre."""
    texts = {"low": "te zwak", "ok": "in balans", "high": "te sterk"}
    return [
        {
            "label": b["label"],
            "db": round(b["db"], 1),
            "width": max(2, round(pos(b["db"]))),
            "range_left": round(pos(b["lo"]), 1),
            "range_width": round(pos(b["hi"]) - pos(b["lo"]), 1),
            "status": b["status"],
            "status_text": texts[b["status"]],
        }
        for b in band_status(balance, ref)
    ]


def guess_kind(r):
    """Raadt of de track een ongemasterde mix of een afgewerkte master is, op basis van de loudness.

    Een mix zit meestal ruim onder -12 LUFS; uitgebrachte tracks (zeker clubmuziek) zitten rond -9 tot -6.
    Geeft (kind, uitleg).
    """
    lufs = r["lufs"]
    if lufs > -11:
        return "master", f"Je track meet {lufs:.1f} LUFS. Dat is zo hard dat het waarschijnlijk al een gemasterde of gelimite track is."
    return "mix", f"Je track meet {lufs:.1f} LUFS. Dat is zacht genoeg voor een ongemasterde mix."


def tip(level, area, title, text, fix=None):
    """level: crit (oplossen), warn (aanpakken), info (let op), good (in orde)."""
    return {"level": level, "area": area, "title": title, "text": text, "fix": fix}


def make_tips(r, kind="mix", genre="house", ref=None):
    """Alle bevindingen, gesorteerd op belang. kind is "mix" of "master". ref: zie get_reference."""
    name = GENRE_NAMES[genre]
    ref = ref or get_reference(genre)
    tips = []

    # --- Headroom en clipping ---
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

    # --- Loudness ---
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

    # --- Dynamiek ---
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

    # --- Laag in mono ---
    lc, ld = r.get("low_correlation"), r.get("low_lr_diff_db")
    if lc is not None:
        if lc < 0.5:
            tips.append(tip(
                "crit", "Bas", "Je bas is niet mono",
                f"Onder 120 Hz is de correlatie tussen links en rechts {lc:.2f} (1.0 is identiek). Clubsystemen tellen de bas bij elkaar op tot mono; "
                "bij zo'n lage waarde dooft een groot deel van je kick en bas uit.",
                "Zet bas en kick op mono, bijvoorbeeld met 'Bass Mono' in Utility (Ableton) of een stereo-width-plugin op 0% voor de laagste band. "
                "Haal ook chorus, unison of reverb van je sub af."))
        elif lc < 0.8:
            tips.append(tip(
                "warn", "Bas", "Bas is niet helemaal mono",
                f"Onder 120 Hz is de correlatie tussen links en rechts {lc:.2f}. Op clubsystemen en in mono kan je bas dunner worden.",
                "Zet bas en kick naar het midden. Als je een stereo bas wilt, laat dan alleen het gedeelte boven 120 Hz breder staan."))
        elif lc >= 0.9:
            tips.append(tip(
                "good", "Bas", "Bas is mono",
                f"Je laag staat stevig in het midden (correlatie {lc:.2f}). Dat werkt goed op grote systemen."))
        if ld is not None and abs(ld) > 1:
            kant = "links" if ld > 0 else "rechts"
            tips.append(tip(
                "warn", "Bas", f"Bas leunt naar {kant}",
                f"Het laag is {abs(ld):.1f} dB luider aan de {kant}e kant. Op een stereo systeem klinkt de bas dan niet gecentreerd.",
                "Check de panning van kick, bas en sub en zet ze op het midden."))

    # --- Stereobeeld ---
    if not r["stereo"]:
        tips.append(tip(
            "warn", "Stereo", "Je bestand is mono",
            "Er zit maar één kanaal in je bestand.",
            "Pan een paar sporen een stukje naar links of rechts en gebruik stereo-effecten (reverb, delay) op pads en percussie."))
    else:
        corr, loss, width, lr = r.get("correlation"), r.get("mono_loss_db", 0.0), r.get("width_db"), r.get("lr_diff_db", 0.0)
        if corr is not None and corr < 0:
            tips.append(tip(
                "crit", "Stereo", "Fase-problemen in je mix",
                f"De correlatie tussen links en rechts is negatief ({corr:.2f}). Delen van je mix staan in tegenfase en doven uit in mono.",
                "Zet op de master een correlatiemeter. Draai de fase om op sporen die verdacht klinken, en let op breedte-plugins en stereo-synths."))
        elif loss < -4:
            tips.append(tip(
                "warn", "Stereo", "Mono-compatibiliteit is zwak",
                f"Als je links en rechts optelt, verlies je {abs(loss):.1f} dB aan volume. Dat betekent dat een deel van je mix onder bepaalde omstandigheden "
                "(mono-speakers, telefoons, grote PA's) gaat wegvallen.",
                "Luister je mix in mono. Wat verdwijnt, is vaak een stereo-effect of een gespreide synth. Verminder breedte-effecten op de belangrijkste elementen."))
        elif width is not None and width > -3:
            tips.append(tip(
                "warn", "Stereo", "Stereobeeld is erg breed",
                f"Het zijsignaal is slechts {abs(width):.1f} dB zachter dan het middensignaal. Dat is breed: er blijft weinig 'centrum' over.",
                "Houd kick, bas, snare en lead-vocal in het midden en spreid alleen pads, hats en effecten."))
        elif width is not None and width < -18:
            tips.append(tip(
                "info", "Stereo", "Stereobeeld is smal",
                f"Het zijsignaal is {abs(width):.1f} dB zachter dan het middensignaal. De mix klinkt daardoor dicht op elkaar.",
                "Maak pads, hats en percussie wat breder met panning of een stereo-width-plugin, en laat de bas in het midden."))
        else:
            tips.append(tip(
                "good", "Stereo", "Stereobeeld en mono-compatibiliteit zijn goed",
                f"Je verliest {abs(loss):.1f} dB bij optellen tot mono en het zijsignaal ligt {abs(width):.1f} dB onder het midden. Dat is een evenwichtig beeld."))
        if abs(lr) > 1.5:
            kant = "links" if lr > 0 else "rechts"
            tips.append(tip(
                "warn", "Stereo", f"Mix is scheef naar {kant}",
                f"De {kant}e kant is {abs(lr):.1f} dB luider dan de andere. Het stereobeeld voelt niet in balans.",
                "Controleer de panning en de volumes van je sporen. Zet een balansmeter op de master."))

    # --- DC-offset ---
    if r.get("dc_offset", 0) > 0.01:
        tips.append(tip(
            "warn", "Technisch", "DC-offset in je bestand",
            f"Het gemiddelde van je signaal ligt niet op nul ({r['dc_offset']:.3f}). Dat kost headroom en kan klikken veroorzaken bij knippen of crossfades.",
            "Zet een high-pass (rond 20 Hz) op de master of op de bron die de offset veroorzaakt."))

    # --- Frequentiebalans t.o.v. het genre ---
    bands = band_status(r["balance"], ref)
    off = sorted((b for b in bands if b["status"] != "ok"), key=lambda b: -b["dev"])
    for b in off[:3]:
        title, text, fix = BAND_ADVICE[(b["key"], b["status"])]
        level = "warn" if b["dev"] > 3 else "info"
        measured = (f" Gemeten: {b['db']:.1f} dB; voor {name} verwacht ik tussen {b['lo']} en {b['hi']} dB.")
        tips.append(tip(level, "Frequentiebalans", title, text + measured, fix))
    if not off:
        tips.append(tip(
            "good", "Frequentiebalans", f"Frequentiebalans past bij {name}",
            f"Alle zes de banden liggen binnen het referentiebereik voor {name}. Je opbouw van laag naar hoog is evenwichtig."))

    # --- Tempo ---
    bpm = r.get("bpm")
    if bpm is not None:
        lo, hi = ref["bpm"]
        if bpm < lo - 2 or bpm > hi + 2:
            tips.append(tip(
                "info", "Tempo", f"Tempo wijkt af van {name}",
                f"Ik schat je tempo op ongeveer {bpm:.0f} BPM. {name} ligt meestal tussen {lo} en {hi} BPM. "
                "Een tempo daarbuiten is geen fout, maar het wijkt af van wat DJ's en dansvloeren van dit genre gewend zijn.",
                "Controleer het tempo in je DAW. Klopt het niet met mijn schatting, dan kan het zijn dat mijn meting niet goed werkte bij een ritme met veel syncopen."))
        else:
            tips.append(tip(
                "good", "Tempo", f"Tempo past bij {name}",
                f"Ik schat je tempo op ongeveer {bpm:.0f} BPM, wat past bij {name} ({lo}-{hi} BPM)."))

    # --- Genre-tip ---
    title, text, fix = GENRE_TIPS[genre]
    tips.append(tip("info", f"Tip voor {name}", title, text, fix))

    return sorted(tips, key=lambda t: LEVEL_ORDER[t["level"]])


def _plural(n, one, many):
    return f"{n} {one if n == 1 else many}"


def make_summary(tips, genre):
    """Eindoordeel: status, kopregel en toelichting."""
    name = GENRE_NAMES[genre]
    crit = sum(t["level"] == "crit" for t in tips)
    warn = sum(t["level"] == "warn" for t in tips)
    good = sum(t["level"] == "good" for t in tips)
    counts = {"crit": crit, "warn": warn, "good": good}
    if crit:
        return {"status": "crit", "headline": "Eerst dit oplossen",
                "text": f"Voor {name} vind ik {_plural(crit, 'serieus probleem', 'serieuze problemen')} en "
                        f"{_plural(warn, 'punt', 'punten')} om aan te scherpen. Pak de rode punten als eerste aan.",
                "counts": counts}
    if warn:
        return {"status": "warn", "headline": "Bijna klaar",
                "text": f"Geen grote problemen, wel {_plural(warn, 'punt', 'punten')} waarmee je mix voor {name} nog beter wordt.",
                "counts": counts}
    return {"status": "good", "headline": "Technisch in orde",
            "text": f"Ik vind geen problemen in je mix voor {name}. De metingen liggen binnen wat gangbaar is.",
            "counts": counts}


def make_metrics(r, genre, ref=None):
    """Kernmetingen voor het overzicht bovenaan."""
    lo, hi = (ref or get_reference(genre))["bpm"]
    lc = r.get("low_correlation")
    width = r.get("width_db")
    lra = r.get("lra")
    bpm = r.get("bpm")
    return [
        {"label": "Loudness", "value": f"{r['lufs']:.1f}", "unit": "LUFS", "hint": f"luide delen {r['lufs_drop']:.1f}"},
        {"label": "True peak", "value": f"{r['true_peak_db']:.1f}", "unit": "dBTP", "hint": "hoogste piek"},
        {"label": "Dynamiek (PLR)", "value": f"{r['plr_drop']:.1f}", "unit": "dB", "hint": "piek t.o.v. gemiddeld"},
        {"label": "Loudness range", "value": f"{lra:.1f}" if lra is not None else "-", "unit": "LU", "hint": "contrast in je track"},
        {"label": "Tempo", "value": f"{bpm:.0f}" if bpm is not None else "-", "unit": "BPM", "hint": f"genre {lo}-{hi}"},
        {"label": "Bas in mono", "value": f"{lc:.2f}" if lc is not None else "-", "unit": "", "hint": "1.00 is mono"},
        {"label": "Mono-verlies", "value": f"{abs(r.get('mono_loss_db', 0.0)):.1f}" if r["stereo"] else "-", "unit": "dB", "hint": "bij optellen L+R"},
        {"label": "Stereobreedte", "value": f"{abs(width):.1f}" if width is not None else "-", "unit": "dB", "hint": "zij onder midden"},
    ]


def make_stats(r):
    """Extra statistieken voor de tab met grafieken."""
    st = r["stats"]
    key = r.get("key")
    if key:
        if key["confidence"] >= 0.7:
            zeker = "redelijk zeker"
        elif key["confidence"] >= 0.5:
            zeker = "onzeker"
        else:
            zeker = "erg onzeker"
        key_card = {"label": "Toonsoort (schatting)", "value": key["name"], "unit": "", "hint": f"Camelot {key['camelot']} · {zeker}"}
    else:
        key_card = {"label": "Toonsoort (schatting)", "value": "-", "unit": "", "hint": "niet te bepalen"}

    low_share = sum(10 ** (r["balance"][b] / 10) for b in ("sub", "bass")) * 100
    loudest = st.get("loudest_s")
    ch = "stereo" if st["channels"] == 2 else "mono" if st["channels"] == 1 else f"{st['channels']} kanalen"
    return [
        key_card,
        {"label": "Energie onder 120 Hz", "value": f"{low_share:.0f}", "unit": "%", "hint": "aandeel van het totaal"},
        {"label": "Helderheid", "value": f"{st['centroid_hz'] / 1000:.1f}", "unit": "kHz", "hint": "gemiddelde frequentie"},
        {"label": "Ritmische drukte", "value": f"{st['onsets_per_s']:.1f}", "unit": "per sec", "hint": "aanslagen"},
        {"label": "Luidste moment", "value": fmt_time(loudest) if loudest is not None else "-", "unit": "", "hint": "hoogste loudness"},
        {"label": "Stilte begin / eind", "value": f"{st['intro_silence_s']:.1f} / {st['outro_silence_s']:.1f}", "unit": "s", "hint": "onder -60 dB"},
        {"label": "Bestand", "value": f"{st['sample_rate'] / 1000:g}", "unit": "kHz", "hint": ch},
    ]