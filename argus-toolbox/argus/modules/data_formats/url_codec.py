from urllib.parse import quote, unquote_plus

from argus.core.tool import Tool
from argus.modules.data_formats._hilfe import RICHTUNG, TEXT


class UrlCodec(Tool):
    name = "URL Decode / Encode"
    beschreibung = "Prozent-Kodierung (%20 …) umwandeln"
    kategorie, nr = "01", 4
    felder = [RICHTUNG, TEXT]

    def run(self, e):
        s = self.text(e, "text")
        return unquote_plus(s) if e.get("richtung") == "Decode" else quote(s, safe="")
