from argus.modules.roblox._api import RobloxTool, datum


class UserLookup(RobloxTool):
    name = "User Lookup"
    beschreibung = "Roblox-Profil per Name oder ID"
    nr = 1

    def run(self, e):
        uid, u = self.kopf(e)
        erstellt = datum(u.get("created"))
        return "\n".join([
            f"Name         {u.get('name')}",
            f"Anzeigename  {u.get('displayName')}",
            f"User-ID      {uid}",
            f"Verifiziert  {'ja ✔' if u.get('hasVerifiedBadge') else 'nein'}",
            f"Gesperrt     {'JA' if u.get('isBanned') else 'nein'}",
            f"Erstellt     {erstellt:%d.%m.%Y}" if erstellt else "Erstellt     ?",
            f"Beschreibung {(u.get('description') or '–').strip()[:500]}",
            f"Profil       https://www.roblox.com/users/{uid}/profile",
        ])
