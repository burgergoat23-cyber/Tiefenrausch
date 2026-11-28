from argus.modules.domains._dns import DnsTyp


class MxEintraege(DnsTyp):
    name = "MX-Einträge"
    beschreibung = "Mailserver einer Domain"
    kategorie, nr = "03", 1
    typ = "MX"

    def formatieren(self, eintraege):
        paare = sorted((int(x.split()[0]), x.split()[1].rstrip(".")) for x in eintraege)
        return "\n".join(f"Priorität {p:<5} {h}" for p, h in paare) + "\n\n(kleinere Zahl = wird zuerst benutzt)"
