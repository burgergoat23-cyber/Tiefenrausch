from argus.core.tool import Feld, ToolFehler
from argus.modules.roblox._api import RobloxTool, datum, hole, place_id, zahl


def universe_von(pid: int) -> int:
    d = hole(f"https://apis.roblox.com/universes/v1/places/{pid}/universe", f"Place {pid} gibt es nicht.")
    if not d.get("universeId"):
        raise ToolFehler(f"Zu Place {pid} gibt es kein Universe.")
    return int(d["universeId"])


class GameInfo(RobloxTool):
    name = "Game Info"
    beschreibung = "Spiel: Ersteller, Besuche, aktive Spieler"
    nr = 7
    felder = [Feld("spiel", "Place-ID oder Spiel-Link", hinweis="z. B. https://www.roblox.com/games/1818/…")]

    def run(self, e):
        pid = place_id(self.text(e, "spiel"))
        uid = universe_von(pid)
        d = hole(f"https://games.roblox.com/v1/games?universeIds={uid}")
        spiele = d.get("data") or []
        if not spiele:
            raise ToolFehler("Roblox liefert zu diesem Spiel keine Daten (privat oder gelöscht?).")
        g = spiele[0]
        ersteller = g.get("creator") or {}
        art = "Gruppe" if ersteller.get("type") == "Group" else "Nutzer"
        erstellt, geaendert = datum(g.get("created")), datum(g.get("updated"))
        return "\n".join([
            f"Spiel        {g.get('name')}",
            f"Ersteller    {ersteller.get('name')} ({art})",
            f"Besuche      {zahl(g.get('visits', '?'))}",
            f"Spielen grad {zahl(g.get('playing', '?'))}",
            f"Favoriten    {zahl(g.get('favoritedCount', '?'))}",
            f"Max. Spieler {g.get('maxPlayers', '?')} pro Server",
            f"Genre        {g.get('genre') or '–'}",
            f"Erstellt     {erstellt:%d.%m.%Y}" if erstellt else "Erstellt     ?",
            f"Aktualisiert {geaendert:%d.%m.%Y}" if geaendert else "Aktualisiert ?",
            f"Place-ID     {pid}  ·  Universe-ID {uid}",
            f"Link         https://www.roblox.com/games/{pid}",
        ])
