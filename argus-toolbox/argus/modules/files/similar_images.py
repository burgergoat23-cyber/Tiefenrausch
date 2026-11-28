from PIL import Image

from argus.core import dateien
from argus.core.bildhash import abstand, phash
from argus.core.tool import Feld
from argus.modules.files._basis import ORDNER, DateiTool

BILDER = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tif", ".tiff"}


class SimilarImages(DateiTool):
    name = "Similar Images"
    beschreibung = "Ähnliche Bilder in einem Ordner finden"
    hilfe = "Vergleicht einen „Fingerabdruck“ (Perceptual Hash) – findet auch verkleinerte oder leicht bearbeitete Kopien."
    nr = 13
    felder = [ORDNER, Feld("schwelle", "Toleranz (0 = gleich, 10 = locker)", art="zahl", standard=6),
              Feld("unterordner", "Unterordner mit durchsuchen", art="schalter", standard=True, pflicht=False)]

    def run(self, e):
        ordner = dateien.pfad(self.text(e, "ordner"), ordner=True)
        schwelle = max(0, min(20, int(e.get("schwelle") or 6)))
        hashes = []
        for p in dateien.dateien_in(ordner, rekursiv=bool(e.get("unterordner", True)), endungen=BILDER):
            try:
                with Image.open(p) as b:
                    hashes.append((p, phash(b)))
            except Exception:
                continue
            if len(hashes) >= 3000:
                break
        gruppen, vergeben = [], set()
        for i, (p, h) in enumerate(hashes):
            if i in vergeben:
                continue
            gruppe = [(p, 0)]
            for j in range(i + 1, len(hashes)):
                if j not in vergeben:
                    d = abstand(h, hashes[j][1])
                    if d <= schwelle:
                        gruppe.append((hashes[j][0], d))
                        vergeben.add(j)
            if len(gruppe) > 1:
                gruppen.append(gruppe)
        kopf = f"{len(hashes)} Bilder geprüft, {len(gruppen)} Gruppen ähnlicher Bilder"
        if not gruppen:
            return kopf + "\n\nKeine ähnlichen Bilder gefunden."
        zeilen = [kopf]
        for n, g in enumerate(gruppen, 1):
            zeilen.append(f"\nGruppe {n}")
            zeilen += [f"  {'≈' if d else '•'} {p.relative_to(ordner)}" + (f"  (Abstand {d})" if d else "") for p, d in g]
        return "\n".join(zeilen)
