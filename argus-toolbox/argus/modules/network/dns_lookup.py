from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


class DnsLookup(Tool):
    name = "DNS Lookup"
    beschreibung = "A/AAAA-Einträge einer Domain"
    kategorie, nr = "02", 2
    netz = True
    felder = [Feld("domain", "Domain", hinweis="z. B. example.com")]

    def run(self, e):
        d = netz.domain_pruefen(self.text(e, "domain"))
        a = netz.dns_abfrage(d, "A")
        aaaa = netz.dns_abfrage(d, "AAAA")
        if not a and not aaaa:
            raise ToolFehler(f"{d} hat keine A/AAAA-Einträge.")
        zeilen = [f"A     {x}" for x in a] + [f"AAAA  {x}" for x in aaaa]
        return f"{d}\n\n" + "\n".join(zeilen)
