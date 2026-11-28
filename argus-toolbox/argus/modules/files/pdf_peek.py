from pypdf import PdfReader
from pypdf.errors import PdfReadError

from argus.core import dateien
from argus.core.tool import ToolFehler
from argus.modules.files._basis import DateiTool


class PdfPeek(DateiTool):
    name = "PDF Peek"
    beschreibung = "Seitenzahl, Metadaten, Text der ersten Seite"
    nr = 11

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        try:
            r = PdfReader(p)
            if r.is_encrypted:
                try:
                    r.decrypt("")
                except Exception:
                    raise ToolFehler("Das PDF ist mit einem Passwort geschützt.")
            seiten = len(r.pages)
        except PdfReadError as err:
            raise ToolFehler(f"Kein lesbares PDF: {err}")
        m = r.metadata or {}
        zeilen = [f"{p.name}  ·  {dateien.groesse(p.stat().st_size)}", f"Seiten       {seiten}"]
        for k, name in (("/Title", "Titel"), ("/Author", "Autor"), ("/Subject", "Thema"), ("/Creator", "Erstellt mit"),
                        ("/Producer", "Erzeugt von"), ("/CreationDate", "Erstellt am"), ("/ModDate", "Geändert am")):
            if m.get(k):
                zeilen.append(f"{name:<12} {m.get(k)}")
        if r.is_encrypted:
            zeilen.append("Verschlüsselt ja (ohne Passwort lesbar)")
        try:
            erste = r.pages[0]
            box = erste.mediabox
            zeilen.append(f"Seitengröße  {float(box.width) / 72 * 25.4:.0f} × {float(box.height) / 72 * 25.4:.0f} mm")
            if "/JavaScript" in str(r.trailer.get("/Root", {}).get("/Names", {})) or "/OpenAction" in r.trailer.get("/Root", {}):
                zeilen.append("⚠ Enthält Skripte/automatische Aktionen")
            text = (erste.extract_text() or "").strip()
        except Exception:
            text = ""
        zeilen += ["", "TEXT DER ERSTEN SEITE", text[:3000] or "(kein Text – vermutlich ein eingescanntes Bild)"]
        return "\n".join(zeilen)
