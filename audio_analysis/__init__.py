"""De metingen: alles wat je uit een audiobestand kunt halen. Geen advies, geen Flask, alleen getallen.

Gebruik: from audio_analysis import analyse
"""
from .pipeline import analyse
from .settings import MAX_ANALYSIS_S

__all__ = ["analyse", "MAX_ANALYSIS_S"]
