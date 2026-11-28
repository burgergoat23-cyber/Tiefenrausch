import uuid

from argus.core.tool import Feld, Tool, ToolFehler


class UuidGen(Tool):
    name = "UUID v4 Generator"
    beschreibung = "Zufällige UUIDs erzeugen"
    kategorie, nr = "04", 3
    felder = [Feld("anzahl", "Anzahl (1–100)", art="zahl", standard=5),
              Feld("gross", "GROSSBUCHSTABEN", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        n = int(e.get("anzahl") or 1)
        if not 1 <= n <= 100:
            raise ToolFehler("Bitte eine Anzahl von 1 bis 100.")
        ids = [str(uuid.uuid4()) for _ in range(n)]
        return "\n".join(i.upper() if e.get("gross") else i for i in ids)
