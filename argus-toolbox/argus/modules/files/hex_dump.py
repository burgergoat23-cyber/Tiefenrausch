from argus.core import dateien
from argus.core.tool import Feld, ToolFehler
from argus.modules.files._basis import DATEI, DateiTool


def dump(daten: bytes, start: int = 0) -> str:
    zeilen = []
    for i in range(0, len(daten), 16):
        stueck = daten[i:i + 16]
        hexteil = " ".join(f"{b:02x}" for b in stueck[:8]) + "  " + " ".join(f"{b:02x}" for b in stueck[8:])
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in stueck)
        zeilen.append(f"{start + i:08x}  {hexteil:<49}  |{text}|")
    return "\n".join(zeilen)


class HexDump(DateiTool):
    name = "Hex Dump"
    beschreibung = "Die ersten Bytes als Hex-Ansicht"
    nr = 8
    felder = [DATEI, Feld("anzahl", "Bytes (16–4096)", art="zahl", standard=256),
              Feld("start", "Ab Position (Byte)", art="zahl", standard=0, pflicht=False)]

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        n = int(e.get("anzahl") or 256)
        start = int(e.get("start") or 0)
        if not 16 <= n <= 4096 or start < 0:
            raise ToolFehler("Bytes bitte zwischen 16 und 4096, Position ab 0.")
        with p.open("rb") as f:
            f.seek(start)
            daten = f.read(n)
        if not daten:
            raise ToolFehler("An dieser Position gibt es keine Daten mehr.")
        return f"{p.name}  ·  Bytes {start}–{start + len(daten) - 1} von {p.stat().st_size}\n\n" + dump(daten, start)
