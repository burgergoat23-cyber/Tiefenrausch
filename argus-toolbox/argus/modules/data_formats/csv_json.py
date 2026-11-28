import csv
import io
import json

from argus.core.tool import Feld, Tool, ToolFehler


class CsvJson(Tool):
    name = "CSV ↔ JSON"
    beschreibung = "CSV in JSON umwandeln und zurück"
    kategorie, nr = "01", 8
    felder = [Feld("richtung", "Richtung", art="auswahl", optionen=["CSV → JSON", "JSON → CSV"], standard="CSV → JSON"),
              Feld("text", "Eingabe", art="mehrzeilig"),
              Feld("trenner", "Trennzeichen (leer = automatisch)", standard="", pflicht=False)]

    def run(self, e):
        s = self.text(e, "text")
        trenner = (e.get("trenner") or "").replace("\\t", "\t")
        if e.get("richtung") == "CSV → JSON":
            if not trenner:
                try:
                    trenner = csv.Sniffer().sniff(s[:2048], delimiters=",;\t|").delimiter
                except csv.Error:
                    trenner = ","
            zeilen = list(csv.DictReader(io.StringIO(s.strip()), delimiter=trenner))
            return json.dumps(zeilen, indent=2, ensure_ascii=False)
        daten = json.loads(s)
        if isinstance(daten, dict):
            daten = [daten]
        if not isinstance(daten, list) or not all(isinstance(z, dict) for z in daten):
            raise ToolFehler("Für CSV wird eine Liste von Objekten gebraucht, z. B. [{\"a\":1}].")
        spalten: list[str] = []
        for z in daten:
            for k in z:
                if k not in spalten:
                    spalten.append(k)
        out = io.StringIO()
        w = csv.DictWriter(out, fieldnames=spalten, delimiter=trenner or ",", lineterminator="\n")
        w.writeheader()
        for z in daten:
            w.writerow({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in z.items()})
        return out.getvalue()
