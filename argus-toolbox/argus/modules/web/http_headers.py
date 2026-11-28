from rich.markup import escape

from argus.core import netz
from argus.core.tool import Ergebnis
from argus.modules.web._basis import WebTool

PRUEFUNGEN = [
    ("strict-transport-security", "HSTS", "erzwingt HTTPS"),
    ("content-security-policy", "CSP", "verhindert eingeschleuste Skripte"),
    ("x-content-type-options", "X-Content-Type-Options", "kein Raten von Dateitypen"),
    ("x-frame-options", "X-Frame-Options", "Schutz vor Clickjacking"),
    ("referrer-policy", "Referrer-Policy", "weniger Daten an fremde Seiten"),
    ("permissions-policy", "Permissions-Policy", "Kamera/Mikro/Ort beschränkt"),
]


def bewerten(headers) -> tuple[str, list[tuple[bool, str, str]]]:
    erg = []
    for key, name, zweck in PRUEFUNGEN:
        ok = key in headers
        if key == "x-frame-options" and not ok:
            ok = "frame-ancestors" in headers.get("content-security-policy", "")
        erg.append((ok, name, zweck))
    punkte = sum(ok for ok, _, _ in erg)
    note = "A" if punkte >= 6 else "B" if punkte >= 5 else "C" if punkte >= 3 else "D" if punkte >= 2 else "F"
    return note, erg


class HttpHeaders(WebTool):
    name = "HTTP Headers"
    beschreibung = "Sicherheits-Header mit Bewertung"
    nr = 3

    def run(self, e):
        url = netz.url_pruefen(self.text(e, "url"))
        r = netz.http_get(url)
        note, erg = bewerten(r.headers)
        zeilen = [f"{r.url}  ·  Note {note}  ({sum(o for o, _, _ in erg)} von {len(erg)})", ""]
        bunt = [f"[b]{escape(str(r.url))}[/]  ·  Note [bold #FFD873]{note}[/]", ""]
        for ok, name, zweck in erg:
            zeilen.append(f"{'✔' if ok else '✖'} {name:<24} {zweck}")
            bunt.append(f"{'[green]✔' if ok else '[red]✖'}[/] {name:<24} [dim]{zweck}[/]")
        alle = "\n".join(f"  {k}: {v}" for k, v in r.headers.items())
        zeilen += ["", "ALLE HEADER", alle]
        bunt += ["", "[b]ALLE HEADER[/]", escape(alle)]
        return Ergebnis("\n".join(zeilen), markup="\n".join(bunt))
