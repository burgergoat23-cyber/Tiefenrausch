from argus.core.tool import Feld, Tool


class Dedupe(Tool):
    name = "Dedupe Lines"
    beschreibung = "Doppelte Zeilen entfernen"
    kategorie, nr = "04", 8
    felder = [Feld("text", "Text", art="mehrzeilig"),
              Feld("ignorecase", "Groß/klein egal", art="schalter", standard=False, pflicht=False),
              Feld("trim", "Leerzeichen am Rand ignorieren", art="schalter", standard=True, pflicht=False),
              Feld("sortieren", "Ergebnis sortieren", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        zeilen = self.text(e, "text").splitlines()
        gesehen, out = set(), []
        for z in zeilen:
            k = z.strip() if e.get("trim", True) else z
            if e.get("ignorecase"):
                k = k.lower()
            if k in gesehen:
                continue
            gesehen.add(k)
            out.append(z)
        if e.get("sortieren"):
            out.sort(key=str.lower)
        return "\n".join(out) + f"\n\n({len(zeilen)} → {len(out)} Zeilen, {len(zeilen) - len(out)} entfernt)"
