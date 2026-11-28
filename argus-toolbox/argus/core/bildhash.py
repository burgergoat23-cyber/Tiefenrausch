"""Perceptual Hash (pHash) mit numpy – gleiches Verfahren wie die Bibliothek imagehash.

Bild → 32×32 Graustufen → 2D-DCT → obere linke 8×8 Werte → Bit = „über dem Median?“.
Ähnliche Bilder haben fast gleiche Bits; der Abstand ist die Zahl unterschiedlicher Bits.
"""
from __future__ import annotations

import numpy as np
from PIL import Image

_N = 32
_k = np.arange(_N)
_DCT = np.cos(np.pi * (2 * _k[None, :] + 1) * _k[:, None] / (2 * _N))  # DCT-II-Matrix


def phash(bild: Image.Image) -> np.ndarray:
    grau = np.asarray(bild.convert("L").resize((_N, _N), Image.LANCZOS), dtype=np.float64)
    dct = _DCT @ grau @ _DCT.T
    tief = dct[:8, :8]
    return (tief > np.median(tief)).flatten()


def abstand(a: np.ndarray, b: np.ndarray) -> int:
    return int(np.count_nonzero(a != b))
