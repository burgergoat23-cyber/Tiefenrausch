import re

from argus.core.tool import Tool, ToolFehler
from argus.modules.data_formats._hilfe import RICHTUNG, TEXT


class HexCodec(Tool):
    name = "Hex Decode / Encode"
    beschreibung = "Hex ↔ UTF-8-Text"
    kategorie, nr = "01", 5
    felder = [RICHTUNG, TEXT]

    def run(self, e):
        s = self.text(e, "text")
        if e.get("richtung") == "Encode":
            return s.encode("utf-8").hex(" ")
        sauber = re.sub(r"0x|\\x|[\s:,-]", "", s, flags=re.I)
        if len(sauber) % 2 or re.search(r"[^0-9a-fA-F]", sauber):
            raise ToolFehler("Keine gültige Hex-Folge (nur 0–9, A–F, gerade Anzahl).")
        return bytes.fromhex(sauber).decode("utf-8", errors="replace")
