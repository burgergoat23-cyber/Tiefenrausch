import ipaddress

from argus.core.tool import Feld, Tool, ToolFehler


class CidrCheck(Tool):
    name = "CIDR Check"
    beschreibung = "Überschneiden sich zwei Netzbereiche?"
    kategorie, nr = "02", 9
    felder = [Feld("a", "Bereich A", hinweis="z. B. 10.0.0.0/16"),
              Feld("b", "Bereich B (oder einzelne IP)", hinweis="z. B. 10.0.5.0/24")]

    def run(self, e):
        try:
            a = ipaddress.ip_network(self.text(e, "a").strip(), strict=False)
            b = ipaddress.ip_network(self.text(e, "b").strip(), strict=False)
        except ValueError as err:
            raise ToolFehler(f"Ungültiger Bereich: {err}")
        if a.version != b.version:
            return "Kein Überlappen: einer ist IPv4, der andere IPv6."
        if a == b:
            urteil = "Beide Bereiche sind identisch."
        elif a.subnet_of(b):
            urteil = f"A liegt komplett in B."
        elif b.subnet_of(a):
            urteil = f"B liegt komplett in A."
        elif a.overlaps(b):
            urteil = "Die Bereiche überschneiden sich teilweise."
        else:
            urteil = "Kein Überlappen – die Bereiche sind getrennt."
        return (f"{urteil}\n\nA  {a}  ({a.network_address} – {a[-1]}, {a.num_addresses} Adressen)\n"
                f"B  {b}  ({b.network_address} – {b[-1]}, {b.num_addresses} Adressen)")
