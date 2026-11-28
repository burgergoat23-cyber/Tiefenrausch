"""Die neun Kategorien der Toolbox."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Kategorie:
    id: str
    de: str
    en: str
    vip: bool = False
    hinweis: str = ""


KATEGORIEN: list[Kategorie] = [
    Kategorie("01", "Data & Formats", "Data & Formats"),
    Kategorie("02", "Network & IP", "Network & IP"),
    Kategorie("03", "Domains & DNS", "Domains & DNS"),
    Kategorie("04", "Toolbox", "Toolbox"),
    Kategorie("05", "Web & Sites", "Web & Sites", vip=True),
    Kategorie("06", "OSINT & Research", "OSINT & Research", vip=True,
              hinweis="Nur öffentliche Infos. Nicht benutzen, um Personen auszuspionieren."),
    Kategorie("07", "Files & Media", "Files & Media", vip=True),
    Kategorie("08", "Discord", "Discord", vip=True),
    Kategorie("09", "Roblox", "Roblox", vip=True),
]
NACH_ID = {k.id: k for k in KATEGORIEN}
