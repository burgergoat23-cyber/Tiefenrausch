from argus.core import netz
from argus.core.tool import Feld, Tool
from argus.modules.domains.rdap import auswerten, rdap_holen


class DomainVerfuegbar(Tool):
    name = "Domain verfügbar?"
    beschreibung = "Ist eine Domain noch frei? (per RDAP)"
    hilfe = "„Frei“ ist nur ein Hinweis – sicher ist es erst beim Domain-Anbieter."
    kategorie, nr = "03", 8
    netz = True
    felder = [Feld("domain", "Domain", hinweis="z. B. mein-name.de")]

    def run(self, e):
        d = netz.domain_pruefen(self.text(e, "domain"))
        code, daten = rdap_holen(d)
        if code == 404:
            return f"{d}\n\nWahrscheinlich FREI ✔\n(kein Eintrag in der Registry gefunden)"
        i = auswerten(daten)
        return f"{d}\n\nVERGEBEN ✖\nRegistriert seit {i.get('erstellt', '?')}, läuft ab {i.get('ablauf', '?')}"
