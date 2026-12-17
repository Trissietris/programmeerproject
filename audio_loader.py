"""Uploads controleren, opslaan en zo nodig omzetten naar WAV."""
import os
import shutil
import subprocess
import tempfile
from contextlib import contextmanager

MAX_FILE_BYTES = 70 * 1024 * 1024  # per bestand, is nu 70MB
ALLOWED = {".wav", ".mp3", ".flac", ".ogg", ".m4a"}
NEEDS_CONVERT = {".m4a"}  # soundfile kan deze niet lezen, ffmpeg zet ze om naar wav


def find_ffmpeg():
    """Zoek ffmpeg op het systeem, of gebruik de versie van imageio-ffmpeg."""
    path = shutil.which("ffmpeg")
    if path:
        return path
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return None


def check_extension(ext):
    """Geeft een foutmelding als dit bestandstype niet kan, anders None."""
    if ext not in ALLOWED:
        return "Bestandstype niet ondersteund"
    if ext in NEEDS_CONVERT and not find_ffmpeg():
        return "M4A heeft ffmpeg nodig. Voer 'pip install imageio-ffmpeg' uit of upload een WAV, FLAC of MP3."
    return None


def file_extension(filename):
    """De extensie in kleine letters, bijv. ".wav"."""
    return os.path.splitext(filename)[1].lower()


def file_too_big(upload):
    """Is dit geüploade bestand groter dan MAX_FILE_BYTES?"""
    upload.stream.seek(0, os.SEEK_END)
    size = upload.stream.tell()
    upload.stream.seek(0)
    return size > MAX_FILE_BYTES


def convert_to_wav(src):
    out = src + ".wav"
    subprocess.run([find_ffmpeg(), "-y", "-i", src, out], check=True, capture_output=True)
    return out


@contextmanager
def prepared_audio(upload, ext):
    """Geeft het pad van een leesbaar audiobestand en ruimt daarna alles op."""
    tmp = tempfile.NamedTemporaryFile(suffix=ext, delete=False)
    tmp.close()
    paths = [tmp.name]
    try:
        upload.save(tmp.name)
        path = tmp.name
        if ext in NEEDS_CONVERT:
            path = convert_to_wav(tmp.name)
            paths.append(path)
        yield path
    finally:
        for p in paths:
            if os.path.exists(p):
                os.remove(p)
