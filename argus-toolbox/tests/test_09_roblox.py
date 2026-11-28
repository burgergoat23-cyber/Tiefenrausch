import time

import pytest

from conftest import lauf

U = "https://users.roblox.com/v1"


@pytest.fixture(autouse=True)
def schnell(monkeypatch):
    from argus.modules.roblox import _api
    monkeypatch.setattr(_api.DROSSEL, "abstand", 0)


@pytest.fixture
def roblox(fake_http):
    fake_http[f"{U}/usernames/users"] = (200, {"data": [{"id": 1, "name": "Roblox", "displayName": "Roblox"}]})
    fake_http[f"{U}/users/1"] = (200, {"id": 1, "name": "Roblox", "displayName": "Roblox", "description": "Welcome to the Roblox profile!",
                                       "created": "2006-02-27T21:06:40.3Z", "isBanned": False, "hasVerifiedBadge": True})
    fake_http[f"{U}/users/999999999999"] = (404, {"errors": [{"code": 3}]})
    fake_http["https://friends.roblox.com/v1/users/1/friends/count"] = (200, {"count": 0})
    fake_http["https://friends.roblox.com/v1/users/1/followers/count"] = (200, {"count": 12345678})
    fake_http["https://friends.roblox.com/v1/users/1/followings/count"] = (200, {"count": 7})
    return fake_http


def test_user_lookup(roblox):
    t = lauf("UserLookup", nutzer="Roblox").text
    assert "User-ID      1" in t and "Verifiziert  ja" in t and "Erstellt     27.02.2006" in t
    assert lauf("UserLookup", nutzer="https://www.roblox.com/users/1/profile").text == t
    assert "gibt es nicht" in lauf("UserLookup", nutzer="999999999999").warnung
    roblox[f"{U}/usernames/users"] = (200, {"data": []})
    assert "„Niemand123“ gibt es nicht" in lauf("UserLookup", nutzer="Niemand123").warnung
    assert lauf("UserLookup", nutzer="a b").warnung


def test_account_age(roblox):
    t = lauf("AccountAge", nutzer="1").text
    assert "Erstellt     27.02.2006 21:06 UTC" in t and "Jahre" in t


def test_friends_count(roblox):
    assert "Freunde      0" in lauf("FriendsCount", nutzer="1").text


def test_followers_count(roblox):
    assert "Follower     12.345.678" in lauf("FollowersCount", nutzer="1").text


def test_following_count(roblox):
    assert "Folgt        7" in lauf("FollowingCount", nutzer="1").text


def test_group_info(fake_http):
    fake_http["https://groups.roblox.com/v1/groups/7"] = (200, {
        "id": 7, "name": "Roblox", "description": "Offizielle Gruppe", "owner": {"userId": 1, "username": "Roblox"},
        "memberCount": 4200000, "publicEntryAllowed": True, "isLocked": False, "hasVerifiedBadge": True})
    t = lauf("GroupInfo", gruppe="https://www.roblox.com/communities/7/Roblox").text
    assert "Besitzer     Roblox (ID 1)" in t and "Mitglieder   4.200.000" in t and "offen für alle" in t
    fake_http["https://groups.roblox.com/v1/groups/0"] = (400, {})
    assert "gibt es nicht" in lauf("GroupInfo", gruppe="0").warnung


def _spiel(fake_http):
    fake_http["https://apis.roblox.com/universes/v1/places/1818/universe"] = (200, {"universeId": 13058})
    fake_http["https://games.roblox.com/v1/games?universeIds=13058"] = (200, {"data": [{
        "id": 13058, "rootPlaceId": 1818, "name": "Classic: Crossroads", "creator": {"name": "Roblox", "type": "User"},
        "playing": 42, "visits": 13000000, "maxPlayers": 10, "favoritedCount": 99000, "genre": "All",
        "created": "2007-05-01T01:07:04Z", "updated": "2026-01-01T00:00:00Z"}]})


def test_game_info(fake_http):
    _spiel(fake_http)
    t = lauf("GameInfo", spiel="https://www.roblox.com/games/1818/Classic-Crossroads").text
    assert "Classic: Crossroads" in t and "Besuche      13.000.000" in t and "Spielen grad 42" in t
    assert "Universe-ID 13058" in t
    assert lauf("GameInfo", spiel="kein spiel").warnung


def test_place_universe(fake_http):
    _spiel(fake_http)
    assert lauf("PlaceUniverse", spiel="1818").text == "Place-ID     1818\nUniverse-ID  13058"
    fake_http["https://apis.roblox.com/universes/v1/places/5/universe"] = (404, {})
    assert "gibt es nicht" in lauf("PlaceUniverse", spiel="5").warnung


def test_avatar_info(roblox):
    roblox["https://avatar.roblox.com/v1/users/1/avatar"] = (200, {"playerAvatarType": "R15", "assets": [
        {"id": 48474313, "name": "Red Roblox Cap", "assetType": {"id": 8, "name": "Hat"}},
        {"id": 144076760, "name": "Dark Green Shirt", "assetType": {"id": 11, "name": "Shirt"}}], "emotes": []})
    roblox["https://thumbnails.roblox.com/v1/users/avatar"] = (200, {"data": [
        {"targetId": 1, "state": "Completed", "imageUrl": "https://tr.rbxcdn.com/abc/420/420/Avatar/Png"}]})
    t = lauf("AvatarInfo", nutzer="1").text
    assert "Avatar-Typ   R15" in t and "GETRAGEN (2 Items)" in t
    assert "Hat              Red Roblox Cap" in t and "catalog/48474313" in t and "rbxcdn.com" in t


def test_drossel_eine_anfrage_pro_sekunde():
    from argus.core.netz import Drossel

    d = Drossel(0.2)
    start = time.monotonic()
    for _ in range(3):
        d.warte()
    assert time.monotonic() - start >= 0.39


def test_roblox_ohne_cookies(roblox):
    lauf("UserLookup", nutzer="Roblox")
    for anfrage in roblox["_anfragen"][1]:
        assert "cookie" not in anfrage.headers and "authorization" not in anfrage.headers
