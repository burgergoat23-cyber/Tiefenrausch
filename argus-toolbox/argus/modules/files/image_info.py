from PIL import Image

from argus.core import dateien
from argus.core.tool import ToolFehler
from argus.modules.files._basis import DateiTool

MODI = {"1": "Schwarz/Weiß", "L": "Graustufen", "P": "Palette (indiziert)", "RGB": "Farbe (RGB)",
        "RGBA": "Farbe mit Transparenz (RGBA)", "CMYK": "Druckfarben (CMYK)", "LA": "Graustufen + Transparenz",
        "I;16": "16-Bit-Graustufen", "YCbCr": "YCbCr"}


class ImageInfo(DateiTool):
    name = "Image Info"
    beschreibung = "Format, Größe, Farbmodus eines Bildes"
    nr = 2

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        try:
            b = Image.open(p)
        except Exception:
            raise ToolFehler("Das ist kein lesbares Bild.")
        w, h = b.size
        from math import gcd
        g = gcd(w, h) or 1
        zeilen = [f"Datei        {p.name}", f"Format       {b.format} ({b.get_format_mimetype() or '?'})",
                  f"Größe        {w} × {h} Pixel ({w * h / 1e6:.1f} Megapixel)", f"Seitenverh.  {w // g}:{h // g}",
                  f"Farbmodus    {MODI.get(b.mode, b.mode)}", f"Dateigröße   {dateien.groesse(p.stat().st_size)}"]
        if dpi := b.info.get("dpi"):
            zeilen.append(f"DPI          {round(float(dpi[0]))} × {round(float(dpi[1]))}")
        frames = getattr(b, "n_frames", 1)
        if frames > 1:
            zeilen.append(f"Animiert     ja, {frames} Bilder")
        zeilen.append(f"Transparenz  {'ja' if b.mode in ('RGBA', 'LA') or 'transparency' in b.info else 'nein'}")
        zeilen.append(f"EXIF         {'vorhanden' if b.getexif() else 'keine'}")
        if b.info.get("icc_profile"):
            zeilen.append("Farbprofil   eingebettet (ICC)")
        return "\n".join(zeilen)
