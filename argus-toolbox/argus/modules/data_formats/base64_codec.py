import base64
import binascii
import re

from argus.core.tool import Feld, Tool, ToolFehler
from argus.modules.data_formats._hilfe import RICHTUNG, TEXT


class Base64Codec(Tool):
    name = "Base64 Decode / Encode"
    beschreibung = "Base64 ↔ Text (auch URL-sicheres Base64)"
    kategorie, nr = "01", 7
    felder = [RICHTUNG, TEXT,
              Feld("urlsafe", "URL-sicher (- und _ statt + und /)", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        s = self.text(e, "text")
        if e.get("richtung") == "Encode":
            f = base64.urlsafe_b64encode if e.get("urlsafe") else base64.b64encode
            return f(s.encode("utf-8")).decode("ascii")
        sauber = re.sub(r"\s", "", s)
        sauber = sauber.replace("-", "+").replace("_", "/")
        sauber += "=" * (-len(sauber) % 4)
        try:
            roh = base64.b64decode(sauber, validate=True)
        except binascii.Error:
            raise ToolFehler("Kein gültiges Base64.")
        try:
            return roh.decode("utf-8")
        except UnicodeDecodeError:
            raise ToolFehler(f"Gültiges Base64, aber kein Text ({len(roh)} Bytes Binärdaten). Hex: {roh[:32].hex(' ')}…")
