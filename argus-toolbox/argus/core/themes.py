"""Farbschemas. ``main`` = normale Werkzeuge, ``hell`` = Logo oben/Highlights."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Schema:
    key: str
    titel: str
    main: str
    hell: str
    dunkel: str
    flaeche: str  # Kachel-Hintergrund
    grund: str  # Seiten-Hintergrund
    text: str
    gedimmt: str


GOLD = "#FFD873"
GOLD_DUNKEL = "#8A6A1E"

SCHEMAS: dict[str, Schema] = {
    "amber": Schema("amber", "Amber / Signatur", "#FF9A1F", "#FFD873", "#7A4A0E", "#1C140B", "#0E0B08", "#F4E6D2", "#9A8670"),
    "cyan": Schema("cyan", "Cyan", "#1FC8FF", "#9BEFFF", "#0E4E66", "#0B171C", "#080C0E", "#DDF3F8", "#7A9AA2"),
    "gruen": Schema("gruen", "Grün", "#3BE36B", "#B4FFAF", "#145A27", "#0C1A0F", "#080D09", "#DDF6E0", "#7C9A80"),
    "rot": Schema("rot", "Rot", "#FF4A4A", "#FFAFA0", "#6A1414", "#1C0C0C", "#0E0808", "#F8E0DC", "#A07C78"),
}
# Zuordnung zum Intro (eye_intro.THEMES)
INTRO_THEME = {"amber": "amber", "cyan": "cyan", "gruen": "green", "rot": "red"}


def schema(key: str) -> Schema:
    return SCHEMAS.get(key, SCHEMAS["amber"])


def verlauf(a: str, b: str, n: int) -> list[str]:
    """n Farben gleichmäßig von a nach b (Hex)."""
    ra, ga, ba = (int(a[i:i + 2], 16) for i in (1, 3, 5))
    rb, gb, bb = (int(b[i:i + 2], 16) for i in (1, 3, 5))
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        out.append("#%02X%02X%02X" % (round(ra + (rb - ra) * t), round(ga + (gb - ga) * t), round(ba + (bb - ba) * t)))
    return out


def css(s: Schema) -> str:
    """Textual-CSS-Variablen für ein Schema."""
    return f"""
$a-main: {s.main};
$a-hell: {s.hell};
$a-dunkel: {s.dunkel};
$a-flaeche: {s.flaeche};
$a-grund: {s.grund};
$a-text: {s.text};
$a-gedimmt: {s.gedimmt};
$a-gold: {GOLD};
$a-gold-dunkel: {GOLD_DUNKEL};
"""
