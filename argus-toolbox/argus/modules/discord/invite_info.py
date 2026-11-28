import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

STUFEN = {0: "keine", 1: "niedrig (E-Mail bestätigt)", 2: "mittel (5 Min. registriert)",
          3: "hoch (10 Min. auf dem Server)", 4: "sehr hoch (Telefon bestätigt)"}


def code_aus(roh: str) -> str:
    s = roh.strip().rstrip("/")
    m = re.search(r"(?:discord(?:app)?\.com/invite|discord\.gg)/([A-Za-z0-9-]+)", s, re.I)
    code = m.group(1) if m else s
    if not re.fullmatch(r"[A-Za-z0-9-]{2,32}", code):
        raise ToolFehler("Bitte einen Einladungslink wie discord.gg/abc123 oder nur den Code eingeben.")
    return code


class InviteInfo(Tool):
    name = "Invite Info"
    beschreibung = "Server-Infos zu einem öffentlichen Einladungslink"
    hilfe = "Nutzt die öffentliche Discord-Schnittstelle ohne Login. Du trittst dem Server dabei NICHT bei."
    kategorie, nr, vip, netz = "08", 1, True, True
    felder = [Feld("link", "Einladungslink", hinweis="z. B. discord.gg/python")]

    def run(self, e):
        code = code_aus(self.text(e, "link"))
        r = netz.http_get(f"https://discord.com/api/v10/invites/{code}?with_counts=true&with_expiration=true")
        if r.status_code == 404:
            raise ToolFehler("Diese Einladung ist ungültig oder abgelaufen.")
        if r.status_code == 429:
            raise ToolFehler("Discord sagt: zu viele Anfragen. Bitte kurz warten.")
        if r.status_code >= 400:
            raise ToolFehler(f"Discord antwortet mit Fehler {r.status_code}.")
        d = r.json()
        g = d.get("guild") or {}
        kanal = d.get("channel") or {}
        if not g:
            return f"Einladung {code}\n\nKeine Server-Einladung (z. B. Gruppen-Chat)."
        zeilen = [f"Server       {g.get('name')}",
                  f"Beschreibung {g.get('description') or '–'}",
                  f"Mitglieder   {d.get('approximate_member_count', '?'):,}".replace(",", "."),
                  f"Online       {d.get('approximate_presence_count', '?'):,}".replace(",", "."),
                  f"Kanal        #{kanal.get('name', '?')}",
                  f"Server-ID    {g.get('id')}",
                  f"Schutzstufe  {STUFEN.get(g.get('verification_level'), '?')}",
                  f"Läuft ab     {(d.get('expires_at') or 'nie')[:16].replace('T', ' ')}"]
        if g.get("vanity_url_code"):
            zeilen.append(f"Eigener Link discord.gg/{g['vanity_url_code']}")
        merkmale = g.get("features") or []
        if "VERIFIED" in merkmale or "PARTNERED" in merkmale:
            zeilen.append("Status       " + " · ".join(x.title() for x in merkmale if x in ("VERIFIED", "PARTNERED")))
        if g.get("nsfw_level"):
            zeilen.append("⚠ Server ist als „nur ab 18“ markiert")
        return "\n".join(zeilen)
