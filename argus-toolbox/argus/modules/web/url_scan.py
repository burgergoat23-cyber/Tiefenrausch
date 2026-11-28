from urllib.parse import urlsplit

from argus.core import netz
from argus.core.html_lesen import lies
from argus.modules.web._basis import WebTool


class UrlScan(WebTool):
    name = "URL Scan"
    beschreibung = "Alle Links einer Seite (intern/extern)"
    hilfe = "Liest nur diese eine Seite – es werden keine weiteren Seiten besucht."
    nr = 2

    def run(self, e):
        url = netz.url_pruefen(self.text(e, "url"))
        r = netz.http_get(url)
        seite = lies(r.text[:2_000_000], str(r.url))
        host = (urlsplit(str(r.url)).hostname or "").removeprefix("www.")
        intern, extern = [], []
        for link in dict.fromkeys(seite.links):  # doppelte weg, Reihenfolge bleibt
            h = (urlsplit(link).hostname or "").removeprefix("www.")
            (intern if h == host or h.endswith("." + host) else extern).append(link)
        teile = [f"{r.url}\n{len(intern)} interne, {len(extern)} externe Links",
                 "\nINTERN", *("  " + x for x in intern[:300]),
                 "\nEXTERN", *("  " + x for x in extern[:300])]
        return "\n".join(teile)
