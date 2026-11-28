import hashlib

from argus.core import dateien
from argus.core.tool import Feld
from argus.modules.files._basis import DATEI, DateiTool


class FileHash(DateiTool):
    name = "File Hash"
    beschreibung = "SHA-256, MD5, SHA-1 einer Datei"
    hilfe = "Zum Vergleichen mit der Prüfsumme auf einer Download-Seite: einfach unten einfügen."
    nr = 3
    felder = [DATEI, Feld("vergleich", "Erwarteter Hash (optional)", pflicht=False)]

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        hs = {n: hashlib.new(n) for n in ("md5", "sha1", "sha256")}
        with p.open("rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                for h in hs.values():
                    h.update(block)
        werte = {n: h.hexdigest() for n, h in hs.items()}
        zeilen = [f"{p.name}  ·  {dateien.groesse(p.stat().st_size)}", "",
                  f"SHA-256  {werte['sha256']}", f"SHA-1    {werte['sha1']}", f"MD5      {werte['md5']}"]
        soll = "".join((e.get("vergleich") or "").split()).lower()
        if soll:
            treffer = [n.upper() for n, w in werte.items() if w == soll]
            zeilen += ["", f"Vergleich: STIMMT ✔ ({treffer[0]})" if treffer else "Vergleich: STIMMT NICHT ✖"]
        return "\n".join(zeilen)
