import hashlib

from argus.core.tool import Feld, Tool


class HashText(Tool):
    name = "Hash-Text"
    beschreibung = "MD5, SHA-1, SHA-256 eines Textes"
    hilfe = "MD5 und SHA-1 gelten als unsicher – nur zum Vergleichen benutzen."
    kategorie, nr = "04", 4
    felder = [Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        b = self.text(e, "text", pflicht=False).encode("utf-8")
        return "\n".join(f"{n:<8} {hashlib.new(n.replace('-', '').lower(), b).hexdigest()}"
                         for n in ("MD5", "SHA-1", "SHA-256", "SHA-512"))
