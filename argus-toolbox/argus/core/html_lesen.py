"""Kleiner HTML-Leser (nur Standardbibliothek): Titel, Meta-Tags, Links."""
from __future__ import annotations

from html.parser import HTMLParser
from urllib.parse import urljoin, urldefrag


class SeitenLeser(HTMLParser):
    def __init__(self, basis: str = "") -> None:
        super().__init__(convert_charrefs=True)
        self.basis = basis
        self.titel = ""
        self.meta: list[tuple[str, str]] = []
        self.links: list[str] = []
        self.sprache = ""
        self._im_titel = False

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html" and a.get("lang"):
            self.sprache = a["lang"]
        elif tag == "title":
            self._im_titel = True
        elif tag == "meta":
            name = a.get("name") or a.get("property") or a.get("http-equiv")
            if name and "content" in a:
                self.meta.append((name.lower(), a["content"].strip()))
            elif "charset" in a:
                self.meta.append(("charset", a["charset"]))
        elif tag == "a" and a.get("href"):
            href = a["href"].strip()
            if href and not href.lower().startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
                self.links.append(urldefrag(urljoin(self.basis, href))[0])

    def handle_endtag(self, tag):
        if tag == "title":
            self._im_titel = False

    def handle_data(self, data):
        if self._im_titel:
            self.titel += data


def lies(html: str, basis: str = "") -> SeitenLeser:
    p = SeitenLeser(basis)
    try:
        p.feed(html)
        p.close()
    except Exception:  # kaputtes HTML: nehmen, was bis dahin gelesen wurde
        pass
    p.titel = " ".join(p.titel.split())
    return p
