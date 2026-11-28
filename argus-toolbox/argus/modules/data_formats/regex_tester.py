import re

from rich.markup import escape

from argus.core.tool import Ergebnis, Feld, Tool, ToolFehler


class RegexTester(Tool):
    name = "Regex-Tester"
    beschreibung = "Muster + Text → Treffer markiert"
    kategorie, nr = "01", 11
    felder = [Feld("muster", "Muster", hinweis=r"z. B. \d{4}-\d{2}-\d{2}"),
              Feld("text", "Text", art="mehrzeilig"),
              Feld("ignorecase", "Groß/klein egal (i)", art="schalter", standard=False, pflicht=False),
              Feld("multiline", "Mehrzeilig ^ $ (m)", art="schalter", standard=False, pflicht=False)]

    def run(self, e):
        muster = self.text(e, "muster")
        text = self.text(e, "text")
        flags = (re.I if e.get("ignorecase") else 0) | (re.M if e.get("multiline") else 0)
        try:
            rx = re.compile(muster, flags)
        except re.error as err:
            raise ToolFehler(f"Ungültiges Muster: {err}")
        treffer = [m for m in rx.finditer(text) if m.end() > m.start()][:500]
        if not treffer:
            return Ergebnis("Keine Treffer.")
        markiert, pos = [], 0
        for m in treffer:
            markiert.append(escape(text[pos:m.start()]))
            markiert.append(f"[black on #FFD873]{escape(m.group(0))}[/]")
            pos = m.end()
        markiert.append(escape(text[pos:]))
        liste = []
        for i, m in enumerate(treffer, 1):
            zeile = f"{i:>3}. [{m.start()}–{m.end()}] {m.group(0)!r}"
            if m.groups():
                zeile += "  Gruppen: " + ", ".join(repr(g) for g in m.groups())
            liste.append(zeile)
        kopf = f"{len(treffer)} Treffer"
        return Ergebnis(kopf + "\n" + "\n".join(liste),
                        markup=f"[b]{kopf}[/]\n\n" + "".join(markiert) + "\n\n" + escape("\n".join(liste)))
