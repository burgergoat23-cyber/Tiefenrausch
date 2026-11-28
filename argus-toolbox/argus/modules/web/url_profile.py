from urllib.parse import parse_qsl, unquote, urlsplit

from argus.core.tool import Feld, Tool, ToolFehler


class UrlProfile(Tool):
    name = "URL Profile"
    beschreibung = "URL in ihre Teile zerlegen"
    kategorie, nr, vip = "05", 6, True
    felder = [Feld("url", "URL", hinweis="https://user@shop.de:8080/pfad?a=1#teil")]

    def run(self, e):
        roh = self.text(e, "url").strip()
        t = urlsplit(roh if "://" in roh else "https://" + roh)
        try:
            port = t.port
        except ValueError:
            raise ToolFehler("Ungültiger Port in der URL.")
        host = t.hostname or ""
        teile = host.split(".")
        zeilen = [f"Schema       {t.scheme}",
                  f"Benutzer     {t.username or '–'}" + ("  (+ Passwort!)" if t.password else ""),
                  f"Host         {host}",
                  f"Domain       {'.'.join(teile[-2:]) if len(teile) >= 2 else host}",
                  f"Subdomain    {'.'.join(teile[:-2]) or '–'}",
                  f"Endung (TLD) {teile[-1] if len(teile) > 1 else '–'}",
                  f"Port         {port or ('443 (Standard)' if t.scheme == 'https' else '80 (Standard)')}",
                  f"Pfad         {unquote(t.path) or '/'}",
                  f"Anker        {t.fragment or '–'}"]
        params = parse_qsl(t.query, keep_blank_values=True)
        zeilen.append(f"Parameter    {len(params)}")
        zeilen += [f"  {k} = {v}" for k, v in params]
        if host.startswith("xn--") or ".xn--" in host:
            try:
                zeilen.append(f"⚠ Punycode    {host.encode('ascii').decode('idna')}  (Umlaut-Domain – auf Fälschung achten)")
            except UnicodeError:
                pass
        return "\n".join(zeilen)
