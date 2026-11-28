import re

from argus.core.tool import Feld, Tool


def refang(s: str) -> str:
    s = re.sub(r"\bhxxp(s?)", r"http\1", s, flags=re.I)
    s = re.sub(r"\bfxp\b", "ftp", s, flags=re.I)
    s = re.sub(r"\[\.\]|\(\.\)|\{\.\}|\[dot\]|\(dot\)", ".", s, flags=re.I)
    s = re.sub(r"\[@\]|\[at\]|\(at\)", "@", s, flags=re.I)
    s = s.replace("[:]", ":").replace("[://]", "://")
    return s


class UrlRefang(Tool):
    name = "URL Refang"
    beschreibung = "Entschärften Link zurückwandeln"
    kategorie, nr = "04", 13
    felder = [Feld("text", "Entschärfte Links", art="mehrzeilig")]

    def run(self, e):
        return refang(self.text(e, "text"))
