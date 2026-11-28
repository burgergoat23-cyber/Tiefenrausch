import re

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


def repo_name(roh: str) -> str:
    s = roh.strip().removesuffix(".git").rstrip("/")
    s = re.sub(r"^(https?://)?(www\.)?github\.com/", "", s, flags=re.I)
    teile = s.split("/")
    if len(teile) < 2 or not all(re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", t) for t in teile[:2]):
        raise ToolFehler("Bitte so eingeben: besitzer/repo oder die GitHub-Adresse.")
    return f"{teile[0]}/{teile[1]}"


class GithubRepo(Tool):
    name = "GitHub Repo"
    beschreibung = "Öffentliche Infos zu einem Repository"
    kategorie, nr, vip, netz = "06", 2, True, True
    felder = [Feld("repo", "Repository", hinweis="z. B. python/cpython")]

    def run(self, e):
        name = repo_name(self.text(e, "repo"))
        r = netz.http_get(f"https://api.github.com/repos/{name}", headers={"Accept": "application/vnd.github+json"})
        if r.status_code == 404:
            raise ToolFehler(f"Repository {name} nicht gefunden (oder privat).")
        if r.status_code == 403:
            raise ToolFehler("GitHub-Limit erreicht (60 Abfragen pro Stunde ohne Login). Später nochmal.")
        if r.status_code >= 400:
            raise ToolFehler(f"GitHub antwortet mit Fehler {r.status_code}.")
        d = r.json()
        lizenz = (d.get("license") or {}).get("spdx_id") or "keine"
        return "\n".join([
            f"{d.get('full_name')}{'  (Fork)' if d.get('fork') else ''}{'  (archiviert)' if d.get('archived') else ''}",
            f"{d.get('description') or ''}", "",
            f"Sterne       {d.get('stargazers_count', 0):,}".replace(",", "."),
            f"Forks        {d.get('forks_count', 0):,}".replace(",", "."),
            f"Offene Issues {d.get('open_issues_count', 0)}",
            f"Sprache      {d.get('language') or '–'}",
            f"Lizenz       {lizenz}",
            f"Standard-Branch {d.get('default_branch')}",
            f"Erstellt     {(d.get('created_at') or '')[:10]}",
            f"Letzter Push {(d.get('pushed_at') or '')[:10]}",
            f"Webseite     {d.get('homepage') or '–'}",
            f"Link         {d.get('html_url')}",
        ])
