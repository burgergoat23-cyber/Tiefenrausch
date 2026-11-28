from argus.modules.domains._dns import DnsTyp


class CnameEintrag(DnsTyp):
    name = "CNAME"
    beschreibung = "Alias-Name (CNAME) einer (Sub-)Domain"
    hilfe = "Meist bei Subdomains wie www.example.com gesetzt."
    kategorie, nr = "03", 4
    typ = "CNAME"

    def formatieren(self, eintraege):
        return "\n".join("→ " + x.rstrip(".") for x in eintraege)
