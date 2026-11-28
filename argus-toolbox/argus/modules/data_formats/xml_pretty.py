import xml.dom.minidom
from xml.parsers.expat import ExpatError

from argus.core.tool import Feld, Tool, ToolFehler


class XmlPretty(Tool):
    name = "XML Pretty"
    beschreibung = "XML prüfen und schön formatieren"
    kategorie, nr = "01", 12
    felder = [Feld("xml", "XML", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "xml").strip()
        if "<!DOCTYPE" in s.upper() or "<!ENTITY" in s.upper():
            raise ToolFehler("DOCTYPE/ENTITY wird aus Sicherheitsgründen nicht verarbeitet.")
        try:
            dom = xml.dom.minidom.parseString(s.encode("utf-8"))
        except ExpatError as err:
            raise ToolFehler(f"Kein gültiges XML: {err}")
        out = dom.toprettyxml(indent="  ")
        return "\n".join(z for z in out.splitlines() if z.strip())
