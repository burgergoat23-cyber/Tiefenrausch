import difflib

from rich.markup import escape

from argus.core import dateien
from argus.core.tool import Ergebnis, Feld
from argus.modules.files._basis import DateiTool


def als_text(p) -> list[str] | None:
    roh = p.read_bytes()[:5_000_000]
    if b"\x00" in roh[:8000]:
        return None
    try:
        return roh.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return roh.decode("cp1252", errors="replace").splitlines()


class FileCompare(DateiTool):
    name = "File Compare"
    beschreibung = "Sind zwei Dateien gleich? Bei Text: Unterschiede"
    nr = 6
    felder = [Feld("a", "Datei A", art="datei"), Feld("b", "Datei B", art="datei")]

    def run(self, e):
        a = dateien.pfad(self.text(e, "a"))
        b = dateien.pfad(self.text(e, "b"))
        ga, gb = a.stat().st_size, b.stat().st_size
        gleich = ga == gb and dateien.hash_datei(a) == dateien.hash_datei(b)
        kopf = f"A  {a.name}  ({dateien.groesse(ga)})\nB  {b.name}  ({dateien.groesse(gb)})\n\n"
        if gleich:
            return kopf + "Die Dateien sind IDENTISCH ✔ (gleicher SHA-256)"
        ta, tb = als_text(a), als_text(b)
        if ta is None or tb is None:
            return kopf + "Die Dateien sind VERSCHIEDEN ✖ (Binärdateien – keine Zeilenansicht)"
        diff = list(difflib.unified_diff(ta, tb, a.name, b.name, lineterm="", n=2))[:2000]
        bunt = []
        for z in diff:
            farbe = "green" if z.startswith("+") and not z.startswith("+++") else "red" if z.startswith("-") and not z.startswith("---") else "cyan" if z.startswith("@@") else "dim"
            bunt.append(f"[{farbe}]{escape(z)}[/]")
        text = kopf + "Die Dateien sind VERSCHIEDEN ✖\n\n" + "\n".join(diff)
        return Ergebnis(text, markup=escape(kopf) + "[b]Die Dateien sind VERSCHIEDEN ✖[/]\n\n" + "\n".join(bunt))
