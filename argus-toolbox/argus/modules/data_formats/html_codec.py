import html

from argus.core.tool import Feld, Tool
from argus.modules.data_formats._hilfe import TEXT


class HtmlCodec(Tool):
    name = "HTML Unescape / Escape"
    beschreibung = "&amp; &lt; … ↔ normale Zeichen"
    kategorie, nr = "01", 6
    felder = [Feld("richtung", "Richtung", art="auswahl", optionen=["Unescape", "Escape"], standard="Unescape"), TEXT]

    def run(self, e):
        s = self.text(e, "text")
        return html.unescape(s) if e.get("richtung") == "Unescape" else html.escape(s)
