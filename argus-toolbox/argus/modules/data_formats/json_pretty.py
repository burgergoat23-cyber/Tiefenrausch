import json

from argus.core.tool import Feld, Tool


class JsonPretty(Tool):
    name = "JSON Pretty"
    beschreibung = "JSON prüfen und schön formatieren"
    kategorie, nr = "01", 1
    felder = [Feld("json", "JSON", art="mehrzeilig"),
              Feld("einzug", "Einrückung", art="auswahl", optionen=["2", "4", "Tab"], standard="2"),
              Feld("sortieren", "Schlüssel sortieren", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        daten = json.loads(self.text(e, "json"))
        einzug = "\t" if e.get("einzug") == "Tab" else int(e.get("einzug") or 2)
        return json.dumps(daten, indent=einzug, ensure_ascii=False, sort_keys=bool(e.get("sortieren")))
