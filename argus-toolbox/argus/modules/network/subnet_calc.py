import ipaddress

from argus.core.tool import Feld, Tool, ToolFehler


class SubnetCalc(Tool):
    name = "Subnet Calc"
    beschreibung = "Netz, Maske, erste/letzte Adresse, Hosts"
    kategorie, nr = "02", 7
    felder = [Feld("netz", "Netz in CIDR (oder IP + Maske)", hinweis="z. B. 192.168.1.10/24")]

    def run(self, e):
        roh = self.text(e, "netz").strip().replace(" ", "/")
        try:
            n = ipaddress.ip_network(roh, strict=False)
        except ValueError:
            raise ToolFehler("Bitte so eingeben: 192.168.1.0/24 oder 10.0.0.5/255.255.0.0")
        zeilen = [f"Netz          {n.network_address}/{n.prefixlen}"]
        if n.version == 4:
            zeilen += [f"Maske         {n.netmask}", f"Wildcard      {n.hostmask}", f"Broadcast     {n.broadcast_address}"]
        if n.num_addresses > 2 and n.version == 4:
            erste, letzte, hosts = n.network_address + 1, n.broadcast_address - 1, n.num_addresses - 2
        else:
            erste, letzte, hosts = n.network_address, n[-1], n.num_addresses
        zeilen += [f"Erste Adresse {erste}", f"Letzte Adr.   {letzte}",
                   f"Nutzbare Hosts {hosts:,}".replace(",", "."), f"Adressen ges. {n.num_addresses:,}".replace(",", "."),
                   f"Privat        {'ja' if n.is_private else 'nein'}"]
        return "\n".join(zeilen)
