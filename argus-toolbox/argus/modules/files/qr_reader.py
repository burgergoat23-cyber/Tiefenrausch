from PIL import Image

from argus.core import dateien
from argus.core.tool import ToolFehler
from argus.modules.files._basis import DateiTool


class QrReader(DateiTool):
    name = "QR Reader"
    beschreibung = "QR-Code oder Barcode aus einem Bild lesen"
    hilfe = "Vorsicht bei Links aus fremden QR-Codes – erst lesen, dann entscheiden."
    nr = 12

    def run(self, e):
        import zxingcpp

        p = dateien.pfad(self.text(e, "datei"))
        try:
            bild = Image.open(p).convert("RGB")
        except Exception:
            raise ToolFehler("Das ist kein lesbares Bild.")
        codes = zxingcpp.read_barcodes(bild)
        if not codes:
            raise ToolFehler("Kein QR-Code oder Barcode gefunden. Tipp: schärferes oder größeres Bild nehmen.")
        zeilen = [f"{len(codes)} Code(s) gefunden", ""]
        for i, c in enumerate(codes, 1):
            fmt = str(c.format).split(".")[-1]
            zeilen.append(f"{i}. [{fmt}]  {c.text}")
            if c.text.lower().startswith(("http://", "https://")):
                zeilen.append("   → Link (nicht automatisch geöffnet)")
            elif c.text.upper().startswith("WIFI:"):
                zeilen.append("   → WLAN-Zugangsdaten")
        return "\n".join(zeilen)
