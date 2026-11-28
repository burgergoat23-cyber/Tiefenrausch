import math
import secrets
import string

from argus.core.tool import Feld, Tool, ToolFehler

AEHNLICH = set("Il1O0o")


class PasswortGen(Tool):
    name = "Passwort-Generator"
    beschreibung = "Sichere Passwörter erzeugen"
    hilfe = "Nutzt das Modul secrets (kryptografisch sicherer Zufall). Nichts wird gespeichert."
    kategorie, nr = "04", 5
    felder = [Feld("laenge", "Länge (8–128)", art="zahl", standard=20),
              Feld("anzahl", "Anzahl", art="zahl", standard=5),
              Feld("sonder", "Sonderzeichen", art="schalter", standard=True, pflicht=False),
              Feld("aehnlich", "Verwechselbare Zeichen weglassen (Il1O0o)", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        laenge = int(e.get("laenge") or 20)
        anzahl = int(e.get("anzahl") or 1)
        if not 8 <= laenge <= 128 or not 1 <= anzahl <= 50:
            raise ToolFehler("Länge 8–128 und Anzahl 1–50.")
        gruppen = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
        if e.get("sonder", True):
            gruppen.append("!#$%&*+-=?@_")
        if e.get("aehnlich"):
            gruppen = ["".join(c for c in g if c not in AEHNLICH) for g in gruppen]
        alle = "".join(gruppen)
        pw = []
        for _ in range(anzahl):
            while True:  # aus jeder Gruppe mindestens ein Zeichen
                p = "".join(secrets.choice(alle) for _ in range(laenge))
                if all(any(c in g for c in p) for g in gruppen):
                    break
            pw.append(p)
        bits = laenge * math.log2(len(alle))
        return "\n".join(pw) + f"\n\n≈ {bits:.0f} Bit Zufall pro Passwort"
