import math
from collections import Counter

from argus.core import dateien
from argus.modules.files._basis import DateiTool


def entropie(daten: bytes) -> float:
    if not daten:
        return 0.0
    n = len(daten)
    return -sum(c / n * math.log2(c / n) for c in Counter(daten).values())


class FileEntropy(DateiTool):
    name = "File Entropy"
    beschreibung = "Entropie (Hinweis auf verschlüsselt/gepackt)"
    hilfe = "0 = immer gleiches Byte, 8 = reiner Zufall. Über 7,5 ist die Datei meist komprimiert oder verschlüsselt."
    nr = 9

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        daten = p.read_bytes()[:50_000_000]
        h = entropie(daten)
        if h > 7.5: urteil = "sehr hoch – komprimiert (ZIP, JPG, MP4) oder verschlüsselt"
        elif h > 6.0: urteil = "hoch – Programm, gemischte Binärdaten"
        elif h > 4.0: urteil = "mittel – normaler Text oder Dokument"
        else: urteil = "niedrig – viele Wiederholungen"
        balken = "█" * round(h * 4) + "░" * (32 - round(h * 4))
        bloecke = []
        if len(daten) >= 4096:
            schritt = max(1024, len(daten) // 32)
            for i in range(0, len(daten), schritt):
                bloecke.append(entropie(daten[i:i + schritt]))
        zeilen = [f"{p.name}  ·  {dateien.groesse(len(daten))}", "",
                  f"Entropie  {h:.3f} von 8 Bit pro Byte", f"          {balken}", f"Urteil    {urteil}"]
        if bloecke:
            stufen = " ▁▂▃▄▅▆▇█"
            zeilen += ["", "Verlauf über die Datei:", "  " + "".join(stufen[min(8, int(b))] for b in bloecke)]
        return "\n".join(zeilen)
