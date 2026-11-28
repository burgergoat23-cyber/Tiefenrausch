"""Öffentliche Roblox-Web-APIs – ohne Login, ohne Cookies, max. 1 Anfrage/s."""
import re
from datetime import datetime, timezone

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

DROSSEL = netz.Drossel(1.0)
NUTZER = Feld("nutzer", "Roblox-Name oder User-ID", hinweis="z. B. Roblox oder 1")


def hole(url: str, nicht_gefunden: str = "Nicht gefunden.") -> dict:
    DROSSEL.warte()
    r = netz.http_get(url, headers={"Accept": "application/json"})
    if r.status_code in (400, 404):
        raise ToolFehler(nicht_gefunden)
    if r.status_code == 429:
        raise ToolFehler("Roblox sagt: zu viele Anfragen. Bitte kurz warten.")
    if r.status_code >= 400:
        raise ToolFehler(f"Roblox antwortet mit Fehler {r.status_code}.")
    try:
        return r.json()
    except ValueError:
        raise ToolFehler("Antwort von Roblox ist kein gültiges JSON.")


def sende(url: str, daten: dict) -> dict:
    DROSSEL.warte()
    return netz.http_post_json(url, daten)


def user_id(roh: str) -> tuple[int, str | None]:
    """Name oder ID → (ID, Name falls schon bekannt)."""
    s = roh.strip()
    m = re.search(r"roblox\.com/users/(\d+)", s)
    if m:
        return int(m.group(1)), None
    if s.isdigit():
        return int(s), None
    if not re.fullmatch(r"[A-Za-z0-9_]{3,20}", s):
        raise ToolFehler("Roblox-Namen haben 3–20 Zeichen (Buchstaben, Zahlen, _).")
    d = sende("https://users.roblox.com/v1/usernames/users", {"usernames": [s], "excludeBannedUsers": False})
    treffer = d.get("data") or []
    if not treffer:
        raise ToolFehler(f"Roblox-Konto „{s}“ gibt es nicht.")
    return int(treffer[0]["id"]), treffer[0].get("name")


def nutzer(uid: int) -> dict:
    return hole(f"https://users.roblox.com/v1/users/{uid}", f"Roblox-User-ID {uid} gibt es nicht.")


def datum(iso: str | None) -> datetime | None:
    if not iso:
        return None
    try:
        return datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return None


def zahl(n) -> str:
    return f"{n:,}".replace(",", ".") if isinstance(n, int) else str(n)


def place_id(roh: str) -> int:
    s = roh.strip()
    m = re.search(r"roblox\.com/(?:games|[a-z]{2}/games)/(\d+)", s)
    if m:
        return int(m.group(1))
    if s.isdigit():
        return int(s)
    raise ToolFehler("Bitte eine Place-ID (Zahl) oder den Spiel-Link von roblox.com eingeben.")


class RobloxTool(Tool):
    kategorie = "09"
    vip = True
    netz = True
    hilfe = "Öffentliche Roblox-Daten, ohne Login. Höchstens 1 Anfrage pro Sekunde."
    felder = [NUTZER]

    def kopf(self, e) -> tuple[int, dict]:
        uid, _ = user_id(self.text(e, "nutzer"))
        return uid, nutzer(uid)


def jetzt() -> datetime:
    return datetime.now(timezone.utc)
