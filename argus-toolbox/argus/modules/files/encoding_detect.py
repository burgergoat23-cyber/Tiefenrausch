from charset_normalizer import from_bytes

from argus.core import dateien
from argus.core.tool import ToolFehler
from argus.modules.files._basis import DateiTool

BOMS = [(b"\xef\xbb\xbf", "UTF-8 mit BOM"), (b"\xff\xfe\x00\x00", "UTF-32 LE"), (b"\x00\x00\xfe\xff", "UTF-32 BE"),
        (b"\xff\xfe", "UTF-16 LE"), (b"\xfe\xff", "UTF-16 BE")]


NAMEN = {"utf_8": "UTF-8", "cp1252": "Windows-1252 (Westeuropa)", "latin_1": "ISO-8859-1 (Latin-1)",
         "cp1250": "Windows-1250 (Mitteleuropa)", "cp850": "DOS-Codepage 850", "ascii": "ASCII"}


class EncodingDetect(DateiTool):
    name = "Encoding Detect"
    beschreibung = "Zeichenkodierung einer Textdatei erkennen"
    hilfe = "Hilft bei kaputten Umlauten (Ã¤ statt ä) – meist UTF-8 vs. Windows-1252."
    nr = 7

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        roh = p.read_bytes()[:2_000_000]
        if not roh:
            raise ToolFehler("Die Datei ist leer.")
        bom = next((n for b, n in BOMS if roh.startswith(b)), None)
        bester = from_bytes(roh).best()
        if bester is None:
            raise ToolFehler("Keine Textkodierung erkannt – vermutlich eine Binärdatei.")
        enc = bester.encoding
        text = str(bester)
        for bevorzugt in ("utf_8", "cp1252", "latin_1"):  # gleiche Lesart → bekanntere Kodierung nennen
            try:
                if roh.decode(bevorzugt) == text:
                    enc = bevorzugt
                    break
            except UnicodeDecodeError:
                continue
        enc = NAMEN.get(enc, enc)
        zeilenende = "Windows (CRLF)" if b"\r\n" in roh else "Linux/Mac (LF)" if b"\n" in roh else "–"
        vorschau = str(bester)[:300].replace("\r", "")
        zeilen = [f"Kodierung    {bom or enc}", f"Sprache      {bester.language or '?'}",
                  f"Sicherheit   {(1 - bester.chaos) * 100:.0f} %", f"Zeilenende   {zeilenende}",
                  f"BOM          {'ja' if bom else 'nein'}", "", "VORSCHAU", vorschau]
        return "\n".join(zeilen)
