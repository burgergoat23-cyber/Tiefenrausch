"""WHOIS über RDAP (der moderne, maschinenlesbare WHOIS-Nachfolger)."""
from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

RDAP = "https://rdap.org/domain/{}"


def rdap_holen(domain: str):
    """(Statuscode, JSON oder None)."""
    r = netz.http_get(RDAP.format(domain), headers={"Accept": "application/rdap+json"})
    if r.status_code == 404:
        return 404, None
    if r.status_code >= 400:
        raise ToolFehler(f"RDAP-Server antwortet mit Fehler {r.status_code} (Endung evtl. nicht unterstützt).")
    try:
        return r.status_code, r.json()
    except ValueError:
        raise ToolFehler("RDAP-Antwort ist kein gültiges JSON.")


def vcard_name(entity: dict) -> str:
    for feld in entity.get("vcardArray", [None, []])[1]:
        if feld and feld[0] == "fn" and feld[3]:
            return feld[3]
    return entity.get("handle", "")


def auswerten(daten: dict) -> dict:
    out = {"name": daten.get("ldhName", "").lower(), "status": ", ".join(daten.get("status", []))}
    for ev in daten.get("events", []):
        art = ev.get("eventAction")
        datum = (ev.get("eventDate") or "")[:10]
        if art == "registration": out["erstellt"] = datum
        elif art == "expiration": out["ablauf"] = datum
        elif art == "last changed": out["geaendert"] = datum
    for ent in daten.get("entities", []):
        if "registrar" in ent.get("roles", []):
            out["registrar"] = vcard_name(ent)
    out["nameserver"] = [ns.get("ldhName", "").lower() for ns in daten.get("nameservers", [])]
    return out


class WhoisRdap(Tool):
    name = "WHOIS / RDAP"
    beschreibung = "Registrar, Erstell- und Ablaufdatum"
    hilfe = "Abfrage über rdap.org. Persönliche Inhaber-Daten sind meist geschwärzt."
    kategorie, nr = "03", 6
    netz = True
    felder = [Feld("domain", "Domain", hinweis="z. B. example.com")]

    def run(self, e):
        d = netz.domain_pruefen(self.text(e, "domain"))
        code, daten = rdap_holen(d)
        if code == 404:
            raise ToolFehler(f"{d} ist nicht registriert (oder die Endung kennt kein RDAP).")
        i = auswerten(daten)
        zeilen = [f"Domain      {i['name'] or d}",
                  f"Registrar   {i.get('registrar', 'unbekannt')}",
                  f"Erstellt    {i.get('erstellt', 'unbekannt')}",
                  f"Läuft ab    {i.get('ablauf', 'unbekannt')}",
                  f"Geändert    {i.get('geaendert', 'unbekannt')}",
                  f"Status      {i['status'] or 'unbekannt'}"]
        if i["nameserver"]:
            zeilen.append("Nameserver  " + ", ".join(i["nameserver"]))
        return "\n".join(zeilen)
