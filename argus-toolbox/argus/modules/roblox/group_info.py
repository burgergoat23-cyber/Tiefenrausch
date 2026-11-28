import re

from argus.core.tool import Feld, ToolFehler
from argus.modules.roblox._api import RobloxTool, hole, zahl


class GroupInfo(RobloxTool):
    name = "Group Info"
    beschreibung = "Gruppe: Name, Besitzer, Mitglieder"
    nr = 6
    felder = [Feld("gruppe", "Gruppen-ID oder Link", hinweis="z. B. 7")]

    def run(self, e):
        s = self.text(e, "gruppe").strip()
        m = re.search(r"(?:groups|communities)/(\d+)", s)
        gid = m.group(1) if m else s
        if not gid.isdigit():
            raise ToolFehler("Bitte die Gruppen-ID (Zahl) oder den Gruppen-Link eingeben.")
        g = hole(f"https://groups.roblox.com/v1/groups/{gid}", f"Gruppe {gid} gibt es nicht.")
        besitzer = g.get("owner") or {}
        return "\n".join([
            f"Gruppe       {g.get('name')}",
            f"ID           {g.get('id')}",
            f"Besitzer     {besitzer.get('username') or 'niemand (verlassen)'}" + (f" (ID {besitzer['userId']})" if besitzer.get("userId") else ""),
            f"Mitglieder   {zahl(g.get('memberCount', '?'))}",
            f"Beitritt     {'offen für alle' if g.get('publicEntryAllowed') else 'nur auf Anfrage'}",
            f"Verifiziert  {'ja ✔' if g.get('hasVerifiedBadge') else 'nein'}",
            f"Gesperrt     {'JA' if g.get('isLocked') else 'nein'}",
            f"Beschreibung {(g.get('description') or '–').strip()[:500]}",
            f"Link         https://www.roblox.com/communities/{g.get('id')}",
        ])
