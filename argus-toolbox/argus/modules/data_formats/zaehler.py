import re

from argus.core.tool import Feld, Tool


class Zaehler(Tool):
    name = "Zeichen-Zähler"
    beschreibung = "Zeichen, Wörter und Zeilen zählen"
    kategorie, nr = "01", 10
    felder = [Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text", pflicht=False)
        zeilen = 0 if not s else s.count("\n") + (0 if s.endswith("\n") else 1)
        werte = [
            ("Zeichen", len(s)),
            ("Zeichen ohne Leerzeichen", len(re.sub(r"\s", "", s))),
            ("Wörter", len(s.split())),
            ("Zeilen", zeilen),
            ("Absätze", len([a for a in re.split(r"\n\s*\n", s) if a.strip()])),
            ("Bytes (UTF-8)", len(s.encode("utf-8"))),
        ]
        return "\n".join(f"{k:<26}{v}" for k, v in werte)
