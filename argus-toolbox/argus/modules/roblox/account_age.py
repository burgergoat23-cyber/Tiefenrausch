from argus.core.tool import ToolFehler
from argus.modules.roblox._api import RobloxTool, datum, jetzt


class AccountAge(RobloxTool):
    name = "Account Age"
    beschreibung = "Erstelldatum und Alter des Accounts"
    nr = 2

    def run(self, e):
        uid, u = self.kopf(e)
        erstellt = datum(u.get("created"))
        if not erstellt:
            raise ToolFehler("Roblox hat kein Erstelldatum geliefert.")
        tage = (jetzt() - erstellt).days
        hinweis = "  (sehr neu – Vorsicht bei Tauschangeboten)" if tage < 30 else ""
        return "\n".join([
            f"{u.get('name')} (ID {uid})",
            f"Erstellt     {erstellt:%d.%m.%Y %H:%M} UTC",
            f"Alter        {tage // 365} Jahre, {tage % 365} Tage{hinweis}",
            f"Tage gesamt  {tage:,}".replace(",", "."),
        ])
