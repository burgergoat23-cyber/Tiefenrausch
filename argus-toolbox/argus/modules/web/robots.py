from urllib.parse import urlsplit, urlunsplit

from argus.core import netz
from argus.core.tool import ToolFehler
from argus.modules.web._basis import WebTool


class RobotsTxt(WebTool):
    name = "robots.txt lesen"
    beschreibung = "Was Suchmaschinen nicht anschauen sollen"
    nr = 4

    def run(self, e):
        teile = urlsplit(netz.url_pruefen(self.text(e, "url")))
        url = urlunsplit((teile.scheme, teile.netloc, "/robots.txt", "", ""))
        r = netz.http_get(url)
        if r.status_code == 404:
            raise ToolFehler(f"{teile.netloc} hat keine robots.txt.")
        if r.status_code >= 400:
            raise ToolFehler(f"Server antwortet mit Fehler {r.status_code}.")
        text = r.text[:200_000]
        zeilen = [z.strip() for z in text.splitlines()]
        agents = sum(1 for z in zeilen if z.lower().startswith("user-agent"))
        verbote = sum(1 for z in zeilen if z.lower().startswith("disallow") and z.split(":", 1)[1].strip())
        sitemaps = [z.split(":", 1)[1].strip() for z in zeilen if z.lower().startswith("sitemap:")]
        kopf = f"{url}\n{agents} User-Agent-Blöcke, {verbote} Verbote, {len(sitemaps)} Sitemaps"
        if sitemaps:
            kopf += "\nSitemaps: " + ", ".join(sitemaps)
        return kopf + "\n\n" + text.strip()
