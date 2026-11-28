"""Freunde, Follower, Following – drei Werkzeuge mit gleicher Form."""
from argus.modules.roblox._api import RobloxTool, hole, zahl


class _Zaehler(RobloxTool):
    pfad = ""
    wort = ""

    def run(self, e):
        uid, u = self.kopf(e)
        d = hole(f"https://friends.roblox.com/v1/users/{uid}/{self.pfad}/count")
        return f"{u.get('name')} (ID {uid})\n\n{self.wort:<12} {zahl(d.get('count', '?'))}"


class FriendsCount(_Zaehler):
    name = "Friends Count"
    beschreibung = "Anzahl der Freunde"
    nr, pfad, wort = 3, "friends", "Freunde"


class FollowersCount(_Zaehler):
    name = "Followers Count"
    beschreibung = "Anzahl der Follower"
    nr, pfad, wort = 4, "followers", "Follower"


class FollowingCount(_Zaehler):
    name = "Following Count"
    beschreibung = "Wie vielen Leuten das Konto folgt"
    nr, pfad, wort = 5, "followings", "Folgt"
