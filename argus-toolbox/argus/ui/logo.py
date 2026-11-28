"""Großes Pixel-Logo „ARGUS“ mit Farbverlauf (Halbblock-Zeichen)."""
from __future__ import annotations

from rich.style import Style
from rich.text import Text

from argus.core.themes import verlauf

# 5x7-Pixel-Schrift (gleiche Form wie im Auge-Intro)
FONT = {
    "A": " ### |#   #|#   #|#####|#   #|#   #|#   #",
    "R": "#### |#   #|#   #|#### |# #  |#  # |#   #",
    "G": " ####|#    |#    |#  ##|#   #|#   #| ####",
    "U": "#   #|#   #|#   #|#   #|#   #|#   #| ### ",
    "S": " ####|#    |#    | ### |    #|    #|#### ",
}


def pixel(wort: str = "ARGUS", breite: int = 2) -> list[list[bool]]:
    zeilen = [[] for _ in range(7)]
    for i, ch in enumerate(wort):
        muster = FONT[ch].split("|")
        for y in range(7):
            if i:
                zeilen[y].extend([False] * breite)
            for c in muster[y]:
                zeilen[y].extend([c == "#"] * breite)
    return zeilen


def mische(a: str, b: str, t: float) -> str:
    return verlauf(a, b, 101)[max(0, min(100, round(t * 100)))]


def logo(oben: str, unten: str, glanz: float | None = None, wort: str = "ARGUS") -> Text:
    """Logo als Rich-Text. ``glanz`` (0…1) = Position eines hellen Streifens."""
    px = pixel(wort)
    hoehe, breite = len(px), len(px[0])
    farben_y = verlauf(oben, unten, hoehe + 1)
    out = Text(no_wrap=True)
    for zy in range(0, hoehe, 2):
        for x in range(breite):
            top = px[zy][x]
            bot = px[zy + 1][x] if zy + 1 < hoehe else False

            def farbe(y: int) -> str:
                c = farben_y[y]
                if glanz is not None:
                    d = abs(x / breite - glanz) * 8
                    if d < 1:
                        c = mische(c, "#FFFFFF", (1 - d) * 0.55)
                return c

            if top and bot:
                out.append("▀", Style(color=farbe(zy), bgcolor=farbe(zy + 1)))
            elif top:
                out.append("▀", Style(color=farbe(zy)))
            elif bot:
                out.append("▄", Style(color=farbe(zy + 1)))
            else:
                out.append(" ")
        if zy + 2 < hoehe:
            out.append("\n")
    return out
