import re
import shutil

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


def befehl_fuer(ziel: str, hops: int) -> list[str]:
    if netz.WINDOWS:
        return ["tracert", "-d", "-h", str(hops), "-w", "1000", ziel]
    if shutil.which("traceroute"):
        return ["traceroute", "-n", "-m", str(hops), "-w", "1", "-q", "1", ziel]
    if shutil.which("tracepath"):
        return ["tracepath", "-n", "-m", str(hops), ziel]
    return ["traceroute", ziel]  # ergibt verständliche Meldung „nicht vorhanden“


def auswerten(ausgabe: str) -> list[str]:
    """Nimmt nur die Zeilen mit Sprung-Nummer (Windows und Linux)."""
    sprünge = []
    for z in ausgabe.splitlines():
        if re.match(r"^\s*\d+[:\s]", z):
            sprünge.append(re.sub(r"\s+", " ", z.strip()))
    return sprünge


class Traceroute(Tool):
    name = "Traceroute"
    beschreibung = "Weg zu einem Ziel anzeigen"
    hilfe = "Nutzt unter Windows „tracert“. Kann bis zu einer Minute dauern."
    kategorie, nr = "02", 3
    netz = True
    felder = [Feld("ziel", "Ziel (Host oder IP)", hinweis="z. B. 1.1.1.1"),
              Feld("hops", "Maximale Sprünge (1–30)", art="zahl", standard=20)]

    def run(self, e):
        ziel = netz.host_pruefen(self.text(e, "ziel"))
        hops = int(e.get("hops") or 20)
        if not 1 <= hops <= 30:
            raise ToolFehler("Sprünge bitte zwischen 1 und 30.")
        aus = netz.befehl(befehl_fuer(ziel, hops), timeout=120)
        spruenge = auswerten(aus)
        if not spruenge:
            raise ToolFehler("Keine Antwort – Ziel nicht erreichbar oder Name unbekannt.\n" + aus.strip()[-300:])
        return f"Weg zu {ziel} ({len(spruenge)} Sprünge)\n\n" + "\n".join(spruenge)
