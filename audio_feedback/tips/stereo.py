"""Stereobeeld en mono-compatibiliteit."""
from .common import ref_range, tip


def check_stereo(ctx):
    """Stereobeeld, mono-compatibiliteit en links/rechts-balans."""
    r = ctx.r
    tips = []
    ref = ref_range(ctx, "width")       # breedte van je referentietracks, als je die hebt ingesteld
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
        elif width is not None and ref and not ref[0] <= width <= ref[1]:
            breder = width > ref[1]
            tips.append(tip(
                "info", "Stereo", f"Stereobeeld is {'breder' if breder else 'smaller'} dan je referenties",
                f"Het zijsignaal ligt {abs(width):.1f} dB onder het middensignaal. Bij je referentietracks is dat "
                f"{abs(ref[1]):g} tot {abs(ref[0]):g} dB. Je mix klinkt daardoor {'breder' if breder else 'smaller'} dan je voorbeelden.",
                "Maak pads, hats en effecten wat smaller met minder panning of breedte-effecten, en houd kick en bas in het midden."
                if breder else
                "Maak pads, hats en percussie wat breder met panning of een stereo-width-plugin, en laat de bas in het midden."))
        elif width is not None and ref:
            tips.append(tip(
                "good", "Stereo", "Stereobeeld past bij je referenties",
                f"Het zijsignaal ligt {abs(width):.1f} dB onder het midden, net als bij je referentietracks "
                f"({abs(ref[1]):g} tot {abs(ref[0]):g} dB). Je verliest {abs(loss):.1f} dB bij optellen tot mono."))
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
    return tips
