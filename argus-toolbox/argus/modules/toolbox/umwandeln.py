import codecs
import html
from urllib.parse import quote, unquote_plus

from argus.core.tool import Feld, Tool, ToolFehler

ARTEN = ["URL kodieren", "URL dekodieren", "HTML escape", "HTML unescape", "ROT13", "Text → Hex", "Hex → Text"]


class Umwandeln(Tool):
    name = "Umwandeln"
    beschreibung = "URL / HTML / ROT13 / Hex umwandeln"
    kategorie, nr = "04", 1
    felder = [Feld("art", "Umwandlung", art="auswahl", optionen=ARTEN, standard=ARTEN[0]),
              Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text")
        art = e.get("art")
        if art == "URL kodieren":
            return quote(s, safe="")
        if art == "URL dekodieren":
            return unquote_plus(s)
        if art == "HTML escape":
            return html.escape(s)
        if art == "HTML unescape":
            return html.unescape(s)
        if art == "ROT13":
            return codecs.encode(s, "rot13")
        if art == "Text → Hex":
            return s.encode("utf-8").hex()
        try:
            return bytes.fromhex("".join(s.split())).decode("utf-8", errors="replace")
        except ValueError:
            raise ToolFehler("Keine gültige Hex-Folge.")
