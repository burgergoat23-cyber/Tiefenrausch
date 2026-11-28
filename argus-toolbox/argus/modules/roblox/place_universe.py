from argus.core.tool import Feld
from argus.modules.roblox._api import RobloxTool, place_id
from argus.modules.roblox.game_info import universe_von


class PlaceUniverse(RobloxTool):
    name = "Place → Universe"
    beschreibung = "Place-ID in Universe-ID umwandeln"
    hilfe = "Ein Spiel (Universe) kann mehrere Orte (Places) haben. Viele Schnittstellen brauchen die Universe-ID."
    nr = 8
    felder = [Feld("spiel", "Place-ID oder Spiel-Link")]

    def run(self, e):
        pid = place_id(self.text(e, "spiel"))
        return f"Place-ID     {pid}\nUniverse-ID  {universe_von(pid)}"
