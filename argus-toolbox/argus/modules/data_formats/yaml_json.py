import json

import yaml

from argus.core.tool import Feld, Tool, ToolFehler


class YamlJson(Tool):
    name = "YAML ↔ JSON"
    beschreibung = "YAML in JSON umwandeln und zurück"
    kategorie, nr = "01", 9
    felder = [Feld("richtung", "Richtung", art="auswahl", optionen=["YAML → JSON", "JSON → YAML"], standard="YAML → JSON"),
              Feld("text", "Eingabe", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text")
        if e.get("richtung") == "YAML → JSON":
            try:
                daten = list(yaml.safe_load_all(s))
            except yaml.YAMLError as err:
                raise ToolFehler(f"Kein gültiges YAML: {err}")
            daten = daten[0] if len(daten) == 1 else daten
            return json.dumps(daten, indent=2, ensure_ascii=False, default=str)
        return yaml.safe_dump(json.loads(s), allow_unicode=True, sort_keys=False)
