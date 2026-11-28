import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


def befehl_fuer(ziel: str, anzahl: int) -> list[str]:
    if netz.WINDOWS:
        return ["ping", "-n", str(anzahl), "-w", "2000", ziel]
    return ["ping", "-c", str(anzahl), "-W", "2", ziel]


def auswerten(aus: str) -> tuple[list[float], int]:
    """Zeiten in ms und Anzahl gesendeter Pakete (Windows deutsch/englisch + Linux)."""
    zeiten = [float(x.replace(",", ".")) for x in re.findall(r"(?:Zeit|time)\s*[=<]\s*([\d.,]+)\s*ms", aus, re.I)]
    m = re.search(r"(?:Gesendet|Sent)\s*=\s*(\d+)", aus) or re.search(r"(\d+) packets transmitted", aus)
    gesendet = int(m.group(1)) if m else len(zeiten)
    return zeiten, gesendet


class PingTest(Tool):
    name = "Ping Test"
    beschreibung = "Erreichbar? Wie schnell?"
    kategorie, nr = "02", 5
    netz = True
    felder = [Feld("ziel", "Ziel (Host oder IP)", hinweis="z. B. 1.1.1.1"),
              Feld("anzahl", "Anzahl Pings (1–10)", art="zahl", standard=4)]

    def run(self, e):
        ziel = netz.host_pruefen(self.text(e, "ziel"))
        n = int(e.get("anzahl") or 4)
        if not 1 <= n <= 10:
            raise ToolFehler("Bitte 1 bis 10 Pings.")
        aus = netz.befehl(befehl_fuer(ziel, n), timeout=n * 3 + 10)
        zeiten, gesendet = auswerten(aus)
        if not zeiten:
            raise ToolFehler(f"{ziel} antwortet nicht (oder Ping wird blockiert).")
        verlust = 100 * (gesendet - len(zeiten)) / max(gesendet, 1)
        bewertung = "sehr schnell" if min(zeiten) < 20 else "gut" if min(zeiten) < 60 else "langsam" if min(zeiten) < 150 else "sehr langsam"
        return (f"{ziel} ist erreichbar ✔\n\n"
                f"Antworten   {len(zeiten)} von {gesendet}  ({verlust:.0f} % Verlust)\n"
                f"Minimum     {min(zeiten):.1f} ms\n"
                f"Durchschnitt {sum(zeiten) / len(zeiten):.1f} ms\n"
                f"Maximum     {max(zeiten):.1f} ms\n"
                f"Bewertung   {bewertung}")
