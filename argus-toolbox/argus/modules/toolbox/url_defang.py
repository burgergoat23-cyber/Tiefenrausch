import re

from argus.core.tool import Feld, Tool


def defang(s: str) -> str:
    s = re.sub(r"\bhttp(s?)://", r"hxxp\1://", s, flags=re.I)
    s = re.sub(r"\bftp://", "fxp://", s, flags=re.I)
    # Punkte in Hostnamen/IPs (nicht in normalem Fließtext am Satzende)
    s = re.sub(r"(?<=[A-Za-z0-9])\.(?=[A-Za-z0-9])", "[.]", s)
    s = s.replace("@", "[@]")
    return s


class UrlDefang(Tool):
    name = "URL Defang"
    beschreibung = "Link entschärfen zum Teilen"
    hilfe = "https://x.com → hxxps://x[.]com – so wird der Link nicht anklickbar."
    kategorie, nr = "04", 12
    felder = [Feld("text", "Links / Text", art="mehrzeilig")]

    def run(self, e):
        return defang(self.text(e, "text"))
