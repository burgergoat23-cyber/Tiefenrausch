import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


class GithubProfil(Tool):
    name = "GitHub Profile"
    beschreibung = "Öffentliches GitHub-Profil"
    kategorie, nr, vip, netz = "06", 3, True, True
    felder = [Feld("name", "GitHub-Name", hinweis="z. B. torvalds")]

    def run(self, e):
        n = re.sub(r"^(https?://)?(www\.)?github\.com/", "", self.text(e, "name").strip(), flags=re.I).strip("/@ ")
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", n):
            raise ToolFehler("Ungültiger GitHub-Name.")
        r = netz.http_get(f"https://api.github.com/users/{n}", headers={"Accept": "application/vnd.github+json"})
        if r.status_code == 404:
            raise ToolFehler(f"GitHub-Konto „{n}“ gibt es nicht.")
        if r.status_code == 403:
            raise ToolFehler("GitHub-Limit erreicht (60 Abfragen pro Stunde ohne Login). Später nochmal.")
        if r.status_code >= 400:
            raise ToolFehler(f"GitHub antwortet mit Fehler {r.status_code}.")
        d = r.json()
        return "\n".join([
            f"{d.get('login')}  ({'Organisation' if d.get('type') == 'Organization' else 'Benutzer'})",
            f"Name         {d.get('name') or '–'}",
            f"Bio          {d.get('bio') or '–'}",
            f"Firma        {d.get('company') or '–'}",
            f"Ort          {d.get('location') or '–'}",
            f"Webseite     {d.get('blog') or '–'}",
            f"Repos        {d.get('public_repos', 0)} öffentlich",
            f"Follower     {d.get('followers', 0)}  ·  folgt {d.get('following', 0)}",
            f"Seit         {(d.get('created_at') or '')[:10]}",
            f"Link         {d.get('html_url')}",
        ])
