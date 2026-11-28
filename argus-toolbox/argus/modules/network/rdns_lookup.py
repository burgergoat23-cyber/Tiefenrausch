import ipaddress

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


class RdnsLookup(Tool):
    name = "rDNS Lookup"
    beschreibung = "Hostname zu einer IP"
    kategorie, nr = "02", 8
    netz = True
    felder = [Feld("ip", "IP-Adresse", hinweis="z. B. 8.8.8.8")]

    def run(self, e):
        roh = self.text(e, "ip").strip()
        try:
            ip = str(ipaddress.ip_address(roh))
        except ValueError:
            raise ToolFehler(f"„{roh}“ ist keine gültige IP-Adresse.")
        try:
            namen = netz.dns_abfrage(ip, "PTR")
        except ToolFehler as err:
            if "nicht gefunden" in str(err):
                namen = []
            else:
                raise
        if not namen:
            return f"{ip}\n\nKein Name eingetragen (kein PTR-Eintrag)."
        return f"{ip}\n\n" + "\n".join(n.rstrip(".") for n in namen)
