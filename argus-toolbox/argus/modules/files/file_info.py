from datetime import datetime

from argus.core import dateien
from argus.core.tool import Ergebnis
from argus.modules.files._basis import DateiTool

# (Anfangs-Bytes, Versatz, Typ, typische Endungen)
MAGIC = [
    (b"\x89PNG\r\n\x1a\n", 0, "PNG-Bild", {".png"}),
    (b"\xff\xd8\xff", 0, "JPEG-Bild", {".jpg", ".jpeg", ".jfif"}),
    (b"GIF87a", 0, "GIF-Bild", {".gif"}), (b"GIF89a", 0, "GIF-Bild", {".gif"}),
    (b"RIFF", 0, "RIFF (WebP/WAV/AVI)", {".webp", ".wav", ".avi"}),
    (b"BM", 0, "BMP-Bild", {".bmp"}),
    (b"%PDF", 0, "PDF-Dokument", {".pdf"}),
    (b"PK\x03\x04", 0, "ZIP-Archiv (auch DOCX/XLSX/APK/JAR)", {".zip", ".docx", ".xlsx", ".pptx", ".jar", ".apk", ".odt", ".epub"}),
    (b"PK\x05\x06", 0, "Leeres ZIP-Archiv", {".zip"}),
    (b"Rar!\x1a\x07", 0, "RAR-Archiv", {".rar"}),
    (b"7z\xbc\xaf\x27\x1c", 0, "7-Zip-Archiv", {".7z"}),
    (b"\x1f\x8b", 0, "GZIP-Archiv", {".gz", ".tgz"}),
    (b"MZ", 0, "Windows-Programm (EXE/DLL)", {".exe", ".dll", ".sys", ".scr", ".com"}),
    (b"\x7fELF", 0, "Linux-Programm (ELF)", {"", ".so", ".elf"}),
    (b"ID3", 0, "MP3-Audio", {".mp3"}), (b"\xff\xfb", 0, "MP3-Audio", {".mp3"}),
    (b"OggS", 0, "OGG-Audio/Video", {".ogg", ".oga", ".ogv", ".opus"}),
    (b"fLaC", 0, "FLAC-Audio", {".flac"}),
    (b"ftyp", 4, "MP4/MOV/HEIC (ISO-Medien)", {".mp4", ".m4a", ".mov", ".heic", ".heif", ".m4v", ".avif"}),
    (b"\x1aE\xdf\xa3", 0, "Matroska/WebM-Video", {".mkv", ".webm"}),
    (b"\xd0\xcf\x11\xe0", 0, "Altes Office-Dokument (DOC/XLS/MSG)", {".doc", ".xls", ".ppt", ".msg"}),
    (b"SQLite format 3", 0, "SQLite-Datenbank", {".db", ".sqlite", ".sqlite3"}),
    (b"wOFF", 0, "Webfont (WOFF)", {".woff"}), (b"wOF2", 0, "Webfont (WOFF2)", {".woff2"}),
    (b"\x00\x00\x01\x00", 0, "Windows-Icon", {".ico"}),
    (b"{\\rtf", 0, "RTF-Dokument", {".rtf"}),
]


def erkenne(kopf: bytes) -> tuple[str, set[str]]:
    for sig, versatz, typ, endungen in MAGIC:
        if kopf[versatz:versatz + len(sig)] == sig:
            return typ, endungen
    if kopf.lstrip().startswith((b"<?xml", b"<svg")):
        return "XML/SVG-Text", {".xml", ".svg"}
    if kopf.lstrip()[:15].lower().startswith((b"<!doctype html", b"<html")):
        return "HTML-Seite", {".html", ".htm"}
    try:
        kopf.decode("utf-8")
        if b"\x00" not in kopf:
            return "Text", set()
    except UnicodeDecodeError:
        pass
    return "unbekannt (Binärdaten)", set()


class FileInfo(DateiTool):
    name = "File Info"
    beschreibung = "Größe, Datum, echter Dateityp (Magic Bytes)"
    hilfe = "Der echte Typ wird an den ersten Bytes erkannt – so fallen getarnte Dateien (z. B. EXE als .jpg) auf."
    nr = 5

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        st = p.stat()
        with p.open("rb") as f:
            kopf = f.read(64)
        typ, endungen = erkenne(kopf)
        zeilen = [f"Name         {p.name}", f"Ordner       {dateien.anzeige(p.parent)}",
                  f"Größe        {dateien.groesse(st.st_size)} ({st.st_size:,} Bytes)".replace(",", "."),
                  f"Geändert     {datetime.fromtimestamp(st.st_mtime):%d.%m.%Y %H:%M:%S}",
                  f"Erstellt     {datetime.fromtimestamp(getattr(st, 'st_birthtime', st.st_ctime)):%d.%m.%Y %H:%M:%S}",
                  f"Endung       {p.suffix or '(keine)'}",
                  f"Echter Typ   {typ}",
                  f"Erste Bytes  {kopf[:16].hex(' ')}"]
        warnung = None
        if endungen and p.suffix.lower() not in endungen:
            warnung = f"Endung {p.suffix or '(keine)'} passt nicht zum echten Typ ({typ})!"
            if "Programm" in typ:
                warnung += " Vorsicht – das ist ein getarntes Programm."
        return Ergebnis("\n".join(zeilen), warnung=warnung)
