import ipaddress

from argus.core.tool import Feld, Tool, ToolFehler


def klasse(a: ipaddress.IPv4Address) -> str:
    erstes = int(str(a).split(".")[0])
    if erstes < 128: return "A"
    if erstes < 192: return "B"
    if erstes < 224: return "C"
    if erstes < 240: return "D (Multicast)"
    return "E (reserviert)"


def art(a) -> str:
    if a.is_loopback: return "Loopback (dieser Rechner)"
    if a.is_link_local: return "Link-Local (automatisch vergeben)"
    if a.is_multicast: return "Multicast"
    if a.is_unspecified: return "Unbestimmt"
    if a.version == 4 and a in ipaddress.ip_network("100.64.0.0/10"): return "Carrier-Grade-NAT (Provider)"
    if a.is_private: return "Privat (Heimnetz/Firma)"
    if a.is_reserved: return "Reserviert"
    if a.is_global: return "Öffentlich (Internet)"
    return "Sonderadresse"


class IpProfile(Tool):
    name = "IP Profile"
    beschreibung = "IPv4/IPv6, privat/öffentlich, Klasse"
    kategorie, nr = "02", 6
    felder = [Feld("ip", "IP-Adresse", hinweis="z. B. 192.168.1.20 oder 2001:db8::1")]

    def run(self, e):
        roh = self.text(e, "ip").strip()
        try:
            a = ipaddress.ip_address(roh)
        except ValueError:
            raise ToolFehler(f"„{roh}“ ist keine gültige IP-Adresse.")
        zeilen = [f"Adresse     {a}", f"Version     IPv{a.version}", f"Art         {art(a)}"]
        if a.version == 4:
            zeilen += [f"Klasse      {klasse(a)}", f"Als Zahl    {int(a)}",
                       f"Binär       {'.'.join(f'{int(x):08b}' for x in str(a).split('.'))}",
                       f"Reverse     {a.reverse_pointer}"]
        else:
            zeilen += [f"Ausgeschr.  {a.exploded}", f"Reverse     {a.reverse_pointer}"]
            if a.ipv4_mapped:
                zeilen.append(f"IPv4 darin  {a.ipv4_mapped}")
        return "\n".join(zeilen)
