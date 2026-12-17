"""
Draaiende analyses beheren: niet te veel tegelijk, en de server opwarmen.

Een analyse kost rekentijd en geheugen. Meer dan een paar tegelijk laat de server vastlopen, dus de rest
wacht even en krijgt anders een vriendelijke melding.
"""
import logging
import os
import tempfile
import threading
import warnings
from contextlib import contextmanager

from audio_analysis import analyse

MAX_CONCURRENT = int(os.environ.get("MIXHULP_MAX_JOBS", "2"))
QUEUE_WAIT_S = int(os.environ.get("MIXHULP_QUEUE_WAIT", "30"))
BUSY_MESSAGE = "Het is even druk bij Mixhulp. Probeer het over een minuutje opnieuw."

_slots = threading.BoundedSemaphore(MAX_CONCURRENT)


class Busy(Exception):
    """Alle analyseplekken zijn bezet."""


@contextmanager
def analysis_slot():
    """Gebruik: with analysis_slot(): ... Wacht tot er een plek vrij is; geeft Busy als dat te lang duurt."""
    if not _slots.acquire(timeout=QUEUE_WAIT_S):
        raise Busy()
    try:
        yield
    finally:
        _slots.release()


def warm_up():
    """Draai een korte analyse bij het opstarten, zodat de eerste echte bezoeker niet op de opstarttijd
    van librosa (numba-compilatie) hoeft te wachten."""
    try:
        import numpy as np
        import soundfile as sf
        t = np.linspace(0, 4, 4 * 22050, endpoint=False)
        tone = (0.3 * np.sin(2 * np.pi * 60 * t) * (np.sin(2 * np.pi * 2 * t) > 0)).astype("float32")
        with tempfile.TemporaryDirectory() as tmp, warnings.catch_warnings():
            warnings.simplefilter("ignore")        # een kunstmatige toon geeft librosa-waarschuwingen die niets betekenen
            path = os.path.join(tmp, "warmup.wav")
            sf.write(path, np.stack([tone, tone], axis=1), 22050)
            analyse(path)
            analyse(path, light=True)
    except Exception:
        logging.getLogger(__name__).exception("Opwarmen mislukt (geen probleem, alleen de eerste analyse is trager)")


def start_warm_up():
    """Start het opwarmen op de achtergrond."""
    threading.Thread(target=warm_up, daemon=True).start()
