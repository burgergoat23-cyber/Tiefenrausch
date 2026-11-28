"""Kleine Helfer für Kategorie 01."""
from __future__ import annotations

from argus.core.tool import Feld

RICHTUNG = Feld("richtung", "Richtung", art="auswahl", optionen=["Decode", "Encode"], standard="Decode")
TEXT = Feld("text", "Eingabe", art="mehrzeilig")
