import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

FORMAT = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@([A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+)$")
WEGWERF = {"mailinator.com", "10minutemail.com", "guerrillamail.com", "guerrillamail.de", "sharklasers.com",
           "temp-mail.org", "tempmail.com", "tempmail.net", "yopmail.com", "yopmail.fr", "trashmail.com",
           "trashmail.de", "wegwerfemail.de", "wegwerfmail.de", "einrot.com", "spambog.com", "throwawaymail.com",
           "getnada.com", "maildrop.cc", "dispostable.com", "mailnesia.com", "fakeinbox.com", "mintemail.com",
           "emailondeck.com", "mohmal.com", "tempr.email", "discard.email", "spam4.me", "33mail.com",
           "byom.de", "muell.email", "trash-mail.com", "temp-mail.io", "moakt.com", "mail.tm", "1secmail.com"}
GROSSE = {"gmail.com": "Google", "googlemail.com": "Google", "outlook.com": "Microsoft", "hotmail.com": "Microsoft",
          "live.com": "Microsoft", "icloud.com": "Apple", "gmx.de": "GMX", "gmx.net": "GMX", "web.de": "WEB.DE",
          "t-online.de": "Telekom", "yahoo.com": "Yahoo", "proton.me": "Proton", "protonmail.com": "Proton"}


class EmailRecon(Tool):
    name = "Email Recon"
    beschreibung = "Format, Mailserver (MX), Wegwerf-Adresse?"
    hilfe = "Prüft nur die Domain. Es wird KEINE Mail gesendet und nicht geprüft, ob das Postfach existiert."
    kategorie, nr, vip, netz = "06", 1, True, True
    felder = [Feld("email", "E-Mail-Adresse")]

    def run(self, e):
        adr = self.text(e, "email").strip()
        m = FORMAT.match(adr)
        if not m:
            raise ToolFehler("Das Format ist ungültig (Beispiel: name@domain.de).")
        domain = m.group(1).lower()
        zeilen = ["Format       gültig ✔", f"Domain       {domain}"]
        if domain in GROSSE:
            zeilen.append(f"Anbieter     {GROSSE[domain]} (großer Freemail-Anbieter)")
        zeilen.append(f"Wegwerf      {'JA ⚠ (bekannter Wegwerf-Anbieter)' if domain in WEGWERF else 'nicht bekannt'}")
        try:
            mx = netz.dns_abfrage(domain, "MX")
        except ToolFehler as err:
            if "nicht gefunden" in str(err):
                zeilen.append("Mailserver   ✖ Domain existiert nicht – Adresse kann nicht funktionieren")
                return "\n".join(zeilen)
            raise
        if mx:
            server = sorted((int(x.split()[0]), x.split()[1].rstrip(".")) for x in mx)
            zeilen.append(f"Mailserver   ✔ {len(server)} MX-Einträge")
            zeilen += [f"  {p:<4} {h}" for p, h in server]
        else:
            a = netz.dns_abfrage(domain, "A")
            zeilen.append("Mailserver   ⚠ kein MX – " + ("nur A-Eintrag (Mail evtl. möglich)" if a else "keine Mail möglich"))
        return "\n".join(zeilen)
