from conftest import lauf

HTML = """<!doctype html><html lang="de"><head>
<title>  Beispiel
 Seite </title>
<meta name="description" content="Eine Testseite.">
<meta property="og:title" content="OG Titel">
<meta name="generator" content="WordPress 6.5">
</head><body>
<a href="/kontakt">Kontakt</a> <a href="https://blog.example.com/x">Blog</a>
<a href="https://www.example.com/impressum#oben">Impressum</a>
<a href="https://andere.de/">Andere</a> <a href="mailto:a@b.de">Mail</a> <a href="javascript:void(0)">JS</a>
<a href="/kontakt">doppelt</a>
</body></html>"""


def test_site_info(fake_http):
    fake_http["https://example.com"] = (200, HTML, {"server": "nginx", "content-type": "text/html"})
    t = lauf("SiteInfo", url="example.com").text
    assert "Titel        Beispiel Seite" in t
    assert "Beschreibung Eine Testseite." in t
    assert "og:title" in t and "WordPress 6.5" in t and "server           nginx" in t
    assert "Sprache      de" in t
    ua = fake_http["_anfragen"][1][0].headers["user-agent"]
    assert ua.startswith("ARGUS-Toolbox")


def test_url_scan(fake_http):
    fake_http["https://example.com"] = (200, HTML)
    t = lauf("UrlScan", url="https://example.com/").text
    assert "3 interne, 1 externe Links" in t
    assert "https://example.com/kontakt" in t and "https://andere.de/" in t
    assert "mailto" not in t and "javascript" not in t


def test_http_headers(fake_http):
    fake_http["https://gut.example"] = (200, "", {
        "strict-transport-security": "max-age=63072000", "content-security-policy": "default-src 'self'; frame-ancestors 'none'",
        "x-content-type-options": "nosniff", "referrer-policy": "no-referrer", "permissions-policy": "camera=()"})
    fake_http["https://schlecht.example"] = (200, "", {"server": "Apache"})
    assert "Note A" in lauf("HttpHeaders", url="gut.example").text
    r = lauf("HttpHeaders", url="schlecht.example")
    assert "Note F" in r.text and "✖ HSTS" in r.text and "[red]✖" in r.markup


def test_robots(fake_http):
    fake_http["https://example.com/robots.txt"] = (200, "User-agent: *\nDisallow: /admin\nDisallow:\nSitemap: https://example.com/sm.xml\n")
    t = lauf("RobotsTxt", url="example.com/irgendwo").text
    assert "1 User-Agent-Blöcke, 1 Verbote, 1 Sitemaps" in t and "sm.xml" in t
    fake_http["https://ohne.example/robots.txt"] = (404, "")
    assert "keine robots.txt" in lauf("RobotsTxt", url="ohne.example").warnung


def test_sitemap(fake_http):
    fake_http["https://example.com/sitemap.xml"] = (200, """<?xml version="1.0"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://example.com/</loc></url><url><loc>https://example.com/a</loc></url></urlset>""")
    t = lauf("SitemapXml", url="example.com").text
    assert "2 URLs" in t and "https://example.com/a" in t
    fake_http["https://idx.example/sitemap.xml"] = (200, """<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<sitemap><loc>https://idx.example/s1.xml</loc></sitemap></sitemapindex>""")
    assert "1 Unter-Sitemaps" in lauf("SitemapXml", url="idx.example").text
    fake_http["https://boese.example/sitemap.xml"] = (200, '<!DOCTYPE x [<!ENTITY a "b">]><urlset/>')
    assert "Sicherheitsgründen" in lauf("SitemapXml", url="boese.example").warnung


def test_url_profile():
    t = lauf("UrlProfile", url="https://max@shop.beispiel.de:8080/pfad/s%C3%BC%C3%9F?a=1&b=zwei#teil").text
    assert "Subdomain    shop" in t and "Domain       beispiel.de" in t and "Port         8080" in t
    assert "Pfad         /pfad/süß" in t and "  b = zwei" in t and "Benutzer     max" in t
    assert "Punycode" in lauf("UrlProfile", url="xn--pypal-4ve.com").text


def test_http_response(fake_http):
    fake_http["http://example.com/"] = (301, "", {"location": "https://example.com/"})
    fake_http["https://example.com/"] = (200, "hallo", {"content-type": "text/plain"})
    t = lauf("HttpResponse", url="http://example.com/").text
    assert "Endgültig   200 OK" in t and "Weiterleit. 1" in t
    assert "1. 301 Dauerhaft umgezogen" in t and "Größe       5 Bytes" in t


def test_web_fehler(fake_http):
    assert "nicht gefunden" in lauf("SiteInfo", url="ohne-internet.example").warnung
    assert "http://" in lauf("SiteInfo", url="ftp://x.de").warnung
