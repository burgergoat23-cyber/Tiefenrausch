import base64
import binascii

from argus.core.tool import Feld, Tool, ToolFehler

VERF = {"Base32": (base64.b32encode, base64.b32decode),
        "Base64": (base64.b64encode, base64.b64decode),
        "Base85": (base64.b85encode, base64.b85decode),
        "Ascii85": (base64.a85encode, base64.a85decode)}


class Encoding(Tool):
    name = "Encoding & Decoding"
    beschreibung = "Base32, Base64, Base85 umwandeln"
    kategorie, nr = "04", 2
    felder = [Feld("verfahren", "Verfahren", art="auswahl", optionen=list(VERF), standard="Base64"),
              Feld("richtung", "Richtung", art="auswahl", optionen=["Encode", "Decode"], standard="Encode"),
              Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text")
        enc, dec = VERF[e.get("verfahren") or "Base64"]
        if e.get("richtung") == "Encode":
            return enc(s.encode("utf-8")).decode("ascii")
        roh = s.strip()
        if e.get("verfahren") == "Base32":
            roh = roh.upper().replace(" ", "")
            roh += "=" * (-len(roh) % 8)
        try:
            return dec(roh).decode("utf-8")
        except (binascii.Error, ValueError):
            raise ToolFehler(f"Kein gültiges {e.get('verfahren')}.")
        except UnicodeDecodeError:
            raise ToolFehler("Dekodiert, aber das Ergebnis ist kein Text.")
