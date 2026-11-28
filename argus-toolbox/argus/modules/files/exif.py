from PIL import ExifTags, Image

from argus.core import dateien
from argus.core.tool import Aktion, Ergebnis, ToolFehler
from argus.modules.files._basis import DateiTool

WICHTIG = ["Make", "Model", "LensModel", "DateTimeOriginal", "DateTime", "Software", "Artist", "Copyright",
           "ExposureTime", "FNumber", "ISOSpeedRatings", "FocalLength", "Flash", "Orientation", "ImageDescription"]


DEUTSCH = {"Make": "Hersteller", "Model": "Kamera/Handy", "LensModel": "Objektiv", "DateTimeOriginal": "Aufgenommen",
           "DateTime": "Geändert", "Software": "Software", "Artist": "Fotograf", "Copyright": "Copyright",
           "ExposureTime": "Belichtung (s)", "FNumber": "Blende (f/)", "ISOSpeedRatings": "ISO",
           "FocalLength": "Brennweite (mm)", "Flash": "Blitz", "Orientation": "Ausrichtung",
           "ImageDescription": "Beschreibung"}


def _zahl(x) -> float:
    try:
        return float(x)
    except TypeError:
        return x[0] / x[1]


def gps_umrechnen(gps: dict) -> tuple[float, float] | None:
    try:
        def grad(werte, ref):
            g, m, s = (_zahl(v) for v in werte)
            d = g + m / 60 + s / 3600
            return -d if ref in ("S", "W") else d

        return grad(gps[2], gps[1]), grad(gps[4], gps[3])
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None


def exif_lesen(bild: Image.Image) -> tuple[dict, dict]:
    exif = bild.getexif()
    daten = {ExifTags.TAGS.get(k, str(k)): v for k, v in exif.items()}
    try:
        daten.update({ExifTags.TAGS.get(k, str(k)): v for k, v in exif.get_ifd(ExifTags.IFD.Exif).items()})
    except Exception:
        pass
    try:
        gps = dict(exif.get_ifd(ExifTags.IFD.GPSInfo))
    except Exception:
        gps = {}
    return daten, gps


class ExifDaten(DateiTool):
    name = "EXIF Data"
    beschreibung = "Foto-Metadaten (Kamera, Datum, GPS)"
    hilfe = ("Fotos verraten oft, wo und womit sie gemacht wurden. Mit „Metadaten entfernen“ wird eine "
             "saubere Kopie neben dem Original gespeichert – das Original bleibt unverändert.")
    nr = 1
    aktionen = [Aktion("entfernen", "METADATEN ENTFERNEN & KOPIE SPEICHERN")]

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        try:
            bild = Image.open(p)
        except Exception:
            raise ToolFehler("Das ist kein lesbares Bild.")
        daten, gps = exif_lesen(bild)
        if not daten and not gps:
            return f"{p.name}\n\nKeine EXIF-Metadaten gefunden. ✔"
        zeilen = [f"{p.name}  ·  {len(daten)} EXIF-Felder", ""]
        for k in WICHTIG:
            if k in daten:
                zeilen.append(f"{DEUTSCH.get(k, k):<17} {daten[k]}")
        warnung = None
        if gps:
            pos = gps_umrechnen(gps)
            if pos:
                zeilen += ["", f"GPS-POSITION     {pos[0]:.6f}, {pos[1]:.6f}",
                           f"Karte            https://www.openstreetmap.org/?mlat={pos[0]:.6f}&mlon={pos[1]:.6f}#map=17/{pos[0]:.6f}/{pos[1]:.6f}"]
                warnung = "Dieses Foto enthält den Aufnahme-Ort (GPS)!"
        andere = [k for k in daten if k not in WICHTIG and not k.isdigit() and k not in ("MakerNote", "ExifOffset", "GPSInfo")]
        if andere:
            zeilen += ["", "Weitere Felder: " + ", ".join(sorted(andere)[:40])]
        return Ergebnis("\n".join(zeilen), warnung=warnung)

    def aktion(self, key, e):
        p = dateien.pfad(self.text(e, "datei"))
        try:
            bild = Image.open(p)
            bild.load()
        except Exception:
            raise ToolFehler("Das ist kein lesbares Bild.")
        ziel = p.with_name(f"{p.stem}_ohne_metadaten{p.suffix}")
        n = 2
        while ziel.exists():
            ziel = p.with_name(f"{p.stem}_ohne_metadaten_{n}{p.suffix}")
            n += 1
        # Ausrichtung übernehmen, dann nur die Pixel speichern
        from PIL import ImageOps

        sauber = ImageOps.exif_transpose(bild)
        neu = Image.new(sauber.mode, sauber.size)
        neu.paste(sauber)  # nur Pixel – EXIF/GPS/Kommentare bleiben zurück
        if sauber.mode == "P" and sauber.getpalette():
            neu.putpalette(sauber.getpalette())
        optionen = {"quality": 95} if (bild.format or "").upper() == "JPEG" else {}
        neu.save(ziel, format=bild.format, **optionen)
        return f"Saubere Kopie gespeichert:\n{dateien.anzeige(ziel)}\n\nDas Original wurde nicht verändert."
