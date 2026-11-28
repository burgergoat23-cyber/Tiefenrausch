import phonenumbers
from phonenumbers import carrier, geocoder, timezone
from phonenumbers.phonenumberutil import NumberParseException, PhoneNumberType

from argus.core.tool import Feld, Tool, ToolFehler

TYPEN = {PhoneNumberType.MOBILE: "Handy", PhoneNumberType.FIXED_LINE: "Festnetz",
         PhoneNumberType.FIXED_LINE_OR_MOBILE: "Festnetz oder Handy", PhoneNumberType.TOLL_FREE: "Kostenlos (0800)",
         PhoneNumberType.PREMIUM_RATE: "Teuer (Premium) ⚠", PhoneNumberType.SHARED_COST: "Geteilte Kosten",
         PhoneNumberType.VOIP: "Internet-Telefonie (VoIP)", PhoneNumberType.PERSONAL_NUMBER: "Persönliche Nummer",
         PhoneNumberType.PAGER: "Pager", PhoneNumberType.UAN: "Firmen-Sammelnummer",
         PhoneNumberType.VOICEMAIL: "Mailbox", PhoneNumberType.UNKNOWN: "unbekannt"}


class PhoneRecon(Tool):
    name = "Phone Recon"
    beschreibung = "Land, Region, Typ, ursprünglicher Netzbetreiber"
    hilfe = ("Offline mit der Bibliothek phonenumbers. Der Netzbetreiber ist der ursprüngliche – "
             "bei Rufnummer-Mitnahme kann er heute ein anderer sein.")
    kategorie, nr, vip = "06", 5, True
    felder = [Feld("nummer", "Telefonnummer", hinweis="z. B. +49 151 23456789"),
              Feld("land", "Land, falls ohne +Vorwahl", standard="DE", pflicht=False)]

    def run(self, e):
        roh = self.text(e, "nummer")
        land = (e.get("land") or "DE").strip().upper()[:2]
        try:
            n = phonenumbers.parse(roh, land)
        except NumberParseException:
            raise ToolFehler("Das ist keine erkennbare Telefonnummer.")
        gueltig = phonenumbers.is_valid_number(n)
        region = phonenumbers.region_code_for_number(n)
        zeilen = [
            f"Gültig       {'ja ✔' if gueltig else 'nein ✖ (möglich: ' + ('ja' if phonenumbers.is_possible_number(n) else 'nein') + ')'}",
            f"International {phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.INTERNATIONAL)}",
            f"National     {phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.NATIONAL)}",
            f"E.164        {phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.E164)}",
            f"Land         {geocoder.country_name_for_number(n, 'de') or '?'} ({region or '?'})",
            f"Region       {geocoder.description_for_number(n, 'de') or '–'}",
            f"Typ          {TYPEN.get(phonenumbers.number_type(n), 'unbekannt')}",
            f"Netzbetreiber {carrier.name_for_number(n, 'de') or '–'} (ursprünglich)",
            f"Zeitzone     {', '.join(timezone.time_zones_for_number(n)) or '–'}",
        ]
        return "\n".join(zeilen)
