from collections import defaultdict

from argus.core import dateien
from argus.core.tool import Feld
from argus.modules.files._basis import ORDNER, DateiTool


class DuplicateFinder(DateiTool):
    name = "Duplicate Finder"
    beschreibung = "Exakt gleiche Dateien in einem Ordner finden"
    hilfe = "Vergleicht erst die Größe, dann den SHA-256. Es wird nichts gelöscht."
    nr = 14
    felder = [ORDNER, Feld("unterordner", "Unterordner mit durchsuchen", art="schalter", standard=True, pflicht=False)]

    def run(self, e):
        ordner = dateien.pfad(self.text(e, "ordner"), ordner=True)
        nach_groesse = defaultdict(list)
        anzahl = 0
        for p in dateien.dateien_in(ordner, rekursiv=bool(e.get("unterordner", True))):
            anzahl += 1
            groesse = p.stat().st_size
            if groesse:
                nach_groesse[groesse].append(p)
        gruppen = []
        for groesse, liste in nach_groesse.items():
            if len(liste) < 2:
                continue
            nach_hash = defaultdict(list)
            for p in liste:
                try:
                    nach_hash[dateien.hash_datei(p)].append(p)
                except OSError:
                    continue
            gruppen += [(groesse, g) for g in nach_hash.values() if len(g) > 1]
        gruppen.sort(key=lambda x: -x[0] * (len(x[1]) - 1))
        verschwendet = sum(gr * (len(g) - 1) for gr, g in gruppen)
        kopf = f"{anzahl} Dateien geprüft, {len(gruppen)} Gruppen mit Duplikaten"
        if not gruppen:
            return kopf + "\n\nKeine doppelten Dateien gefunden ✔"
        zeilen = [kopf, f"Unnötig belegt: {dateien.groesse(verschwendet)}"]
        for n, (gr, g) in enumerate(gruppen[:300], 1):
            zeilen.append(f"\nGruppe {n} · {len(g)}× {dateien.groesse(gr)}")
            zeilen += [f"  {p.relative_to(ordner)}" for p in sorted(g)]
        return "\n".join(zeilen)
