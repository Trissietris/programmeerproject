"""Kleine rekenhulpjes."""
import numpy as np


def to_db(x):
    return float(20 * np.log10(max(x, 1e-6)))
