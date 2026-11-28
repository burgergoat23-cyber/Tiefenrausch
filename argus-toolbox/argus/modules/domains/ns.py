from argus.modules.domains._dns import DnsTyp


class NsEintraege(DnsTyp):
    name = "NS-Einträge"
    beschreibung = "Nameserver einer Domain"
    kategorie, nr = "03", 3
    typ = "NS"

    def formatieren(self, eintraege):
        return "\n".join(sorted(x.rstrip(".") for x in eintraege))
