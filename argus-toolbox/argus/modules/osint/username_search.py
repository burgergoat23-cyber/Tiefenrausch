"""Gibt es einen Namen auf 6 Plattformen? Nur „existiert / existiert nicht“ + Link."""
import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


def _status(url, **kw):
    return netz.http_get(url, **kw)


def github(n):
    r = _status(f"https://api.github.com/users/{n}")
    return {200: True, 404: False}.get(r.status_code), f"https://github.com/{n}"


def reddit(n):
    r = _status(f"https://www.reddit.com/user/{n}/about.json")
    return {200: True, 404: False}.get(r.status_code), f"https://www.reddit.com/user/{n}"


def twitch(n):
    # 200 = Name vergeben, 204 = frei
    r = _status(f"https://passport.twitch.tv/usernames/{n.lower()}")
    return {200: True, 204: False}.get(r.status_code), f"https://www.twitch.tv/{n.lower()}"


def youtube(n):
    r = _status(f"https://www.youtube.com/@{n}", folgen=False)
    return {200: True, 404: False}.get(r.status_code), f"https://www.youtube.com/@{n}"


def roblox(n):
    d = netz.http_post_json("https://users.roblox.com/v1/usernames/users",
                            {"usernames": [n], "excludeBannedUsers": False})
    treffer = d.get("data") or []
    if treffer:
        return True, f"https://www.roblox.com/users/{treffer[0]['id']}/profile"
    return False, "https://www.roblox.com"


def steam(n):
    r = _status(f"https://steamcommunity.com/id/{n}")
    if r.status_code != 200:
        return None, f"https://steamcommunity.com/id/{n}"
    fehlt = "The specified profile could not be found" in r.text or "error_ctn" in r.text
    return not fehlt, f"https://steamcommunity.com/id/{n}"


PLATTFORMEN = [("GitHub", github), ("Reddit", reddit), ("Twitch", twitch),
               ("YouTube", youtube), ("Roblox", roblox), ("Steam", steam)]


class UsernameSearch(Tool):
    name = "Username Search"
    beschreibung = "Gibt es den Namen auf 6 Plattformen?"
    hilfe = "GitHub, Reddit, Twitch, YouTube, Roblox, Steam. Zeigt nur, ob der Name existiert – keine Inhalte."
    kategorie, nr, vip, netz = "06", 4, True, True
    felder = [Feld("name", "Benutzername")]

    def run(self, e):
        n = self.text(e, "name").strip().lstrip("@")
        if not re.fullmatch(r"[A-Za-z0-9_.-]{2,40}", n):
            raise ToolFehler("Bitte nur Buchstaben, Zahlen, _ . - (2–40 Zeichen).")
        zeilen, gefunden = [], 0
        for name, pruefen in PLATTFORMEN:
            try:
                da, link = pruefen(n)
            except ToolFehler as err:
                da, link = None, str(err)
            if da:
                gefunden += 1
            zustand = "existiert ✔" if da else "existiert nicht" if da is False else "unklar ?"
            zeilen.append(f"{name:<9} {zustand:<17} {link if da else ''}".rstrip())
        return f"„{n}“ auf {gefunden} von {len(PLATTFORMEN)} Plattformen gefunden\n\n" + "\n".join(zeilen) + \
            "\n\nHinweis: Gleicher Name heißt nicht gleiche Person."
