import json

from rich.markup import escape

from argus.core.tool import Ergebnis, Feld, Tool


class JsonMinify(Tool):
    name = "JSON Minify"
    beschreibung = "JSON auf eine Zeile packen"
    kategorie, nr = "01", 2
    felder = [Feld("json", "JSON", art="mehrzeilig")]

    def run(self, e):
        roh = self.text(e, "json")
        out = json.dumps(json.loads(roh), separators=(",", ":"), ensure_ascii=False)
        return Ergebnis(out, markup=f"{escape(out)}\n\n[dim]{len(roh)} → {len(out)} Zeichen[/]")
