"""Gemeinsame Basis für die DNS-Einzelabfragen."""
from argus.core import netz
from argus.core.tool import Feld, Tool

DOMAIN = Feld("domain", "Domain", hinweis="z. B. example.com")


class DnsTyp(Tool):
    typ = ""
    netz = True
    felder = [DOMAIN]

    def run(self, e):
        d = netz.domain_pruefen(self.text(e, "domain"))
        eintraege = netz.dns_abfrage(d, self.typ)
        if not eintraege:
            return f"{d} hat keine {self.typ}-Einträge."
        return f"{d}  ·  {len(eintraege)} {self.typ}-Einträge\n\n" + self.formatieren(eintraege)

    def formatieren(self, eintraege: list[str]) -> str:
        return "\n".join(x.rstrip(".") for x in eintraege)
