from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

TYPEN = ["A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA", "CAA"]


class AlleEintraege(Tool):
    name = "Alle Einträge"
    beschreibung = "Alle wichtigen DNS-Einträge auf einmal"
    kategorie, nr = "03", 5
    netz = True
    felder = [Feld("domain", "Domain", hinweis="z. B. example.com")]

    def run(self, e):
        d = netz.domain_pruefen(self.text(e, "domain"))
        bloecke, gefunden = [], 0
        for typ in TYPEN:
            try:
                eintraege = netz.dns_abfrage(d, typ)
            except ToolFehler as err:
                if "nicht gefunden" in str(err):
                    raise
                bloecke.append(f"{typ:<6} (Fehler: {err})")
                continue
            gefunden += len(eintraege)
            for x in eintraege or ["–"]:
                bloecke.append(f"{typ:<6} {x}")
        if not gefunden:
            raise ToolFehler(f"Für {d} wurden keine Einträge gefunden.")
        return f"{d}  ·  {gefunden} Einträge\n\n" + "\n".join(bloecke)
