from argus.core import netz
from argus.core.html_lesen import lies
from argus.modules.web._basis import WebTool

WICHTIG = ("description", "keywords", "author", "generator", "robots", "viewport", "theme-color",
           "og:title", "og:description", "og:image", "og:type", "og:site_name", "twitter:card", "charset")
SERVER_KOEPFE = ("server", "x-powered-by", "content-type", "via", "x-generator", "cf-ray", "x-served-by")


class SiteInfo(WebTool):
    name = "Site Info"
    beschreibung = "Titel, Beschreibung, Meta-Tags, Server"
    nr = 1

    def run(self, e):
        url = netz.url_pruefen(self.text(e, "url"))
        r = netz.http_get(url)
        seite = lies(r.text[:2_000_000], str(r.url))
        meta = dict(reversed(seite.meta))
        zeilen = [f"Adresse      {r.url}", f"Status       {r.status_code}",
                  f"Titel        {seite.titel or '(kein Titel)'}",
                  f"Beschreibung {meta.get('description') or meta.get('og:description') or '(keine)'}"]
        if seite.sprache:
            zeilen.append(f"Sprache      {seite.sprache}")
        zeilen.append(f"Links        {len(seite.links)}")
        zeilen.append("\nMETA-TAGS")
        for k in WICHTIG:
            if k in meta and k != "description":
                zeilen.append(f"  {k:<16} {meta[k][:120]}")
        zeilen.append("\nSERVER")
        for k in SERVER_KOEPFE:
            if k in r.headers:
                zeilen.append(f"  {k:<16} {r.headers[k]}")
        return "\n".join(zeilen)
