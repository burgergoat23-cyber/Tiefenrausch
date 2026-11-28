import re
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit, urlunsplit

from argus.core import netz
from argus.core.tool import ToolFehler
from argus.modules.web._basis import WebTool


def lies_sitemap(xml: str) -> tuple[str, list[str]]:
    if re.search(r"<!(DOCTYPE|ENTITY)", xml[:5000], re.I):
        raise ToolFehler("Sitemap enthält DOCTYPE/ENTITY – wird aus Sicherheitsgründen nicht gelesen.")
    try:
        wurzel = ET.fromstring(xml.encode("utf-8"))
    except ET.ParseError as err:
        raise ToolFehler(f"Keine gültige Sitemap (XML-Fehler: {err}).")
    art = "index" if wurzel.tag.endswith("sitemapindex") else "urls"
    locs = [el.text.strip() for el in wurzel.iter() if el.tag.endswith("loc") and el.text]
    return art, locs


class SitemapXml(WebTool):
    name = "sitemap.xml lesen"
    beschreibung = "URLs aus der Sitemap auflisten"
    hilfe = "Ohne Pfad wird /sitemap.xml gelesen. Unter-Sitemaps werden nur aufgelistet, nicht geladen."
    nr = 5

    def run(self, e):
        teile = urlsplit(netz.url_pruefen(self.text(e, "url")))
        pfad = teile.path if teile.path.endswith(".xml") else "/sitemap.xml"
        url = urlunsplit((teile.scheme, teile.netloc, pfad, "", ""))
        r = netz.http_get(url)
        if r.status_code == 404:
            raise ToolFehler(f"Keine Sitemap unter {url} gefunden (Tipp: robots.txt nennt oft den Ort).")
        if r.status_code >= 400:
            raise ToolFehler(f"Server antwortet mit Fehler {r.status_code}.")
        art, locs = lies_sitemap(r.text[:10_000_000])
        if art == "index":
            kopf = f"{url}\nSitemap-Verzeichnis mit {len(locs)} Unter-Sitemaps:"
        else:
            kopf = f"{url}\n{len(locs)} URLs" + (" (die ersten 1000 werden gezeigt)" if len(locs) > 1000 else "")
        return kopf + "\n\n" + "\n".join(locs[:1000])
