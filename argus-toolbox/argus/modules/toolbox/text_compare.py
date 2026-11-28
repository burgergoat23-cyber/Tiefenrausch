import difflib

from rich.markup import escape

from argus.core.tool import Ergebnis, Feld, Tool


class TextCompare(Tool):
    name = "Text Compare"
    beschreibung = "Zwei Texte Zeile für Zeile vergleichen"
    kategorie, nr = "04", 11
    felder = [Feld("a", "Text A (alt)", art="mehrzeilig"), Feld("b", "Text B (neu)", art="mehrzeilig", pflicht=False)]

    def run(self, e):
        a = self.text(e, "a").splitlines()
        b = self.text(e, "b", pflicht=False).splitlines()
        diff = list(difflib.unified_diff(a, b, "A", "B", lineterm="", n=2))
        if not diff:
            return "Die Texte sind gleich."
        plus = sum(1 for z in diff if z.startswith("+") and not z.startswith("+++"))
        minus = sum(1 for z in diff if z.startswith("-") and not z.startswith("---"))
        bunt = []
        for z in diff:
            if z.startswith("+") and not z.startswith("+++"):
                bunt.append(f"[green]{escape(z)}[/]")
            elif z.startswith("-") and not z.startswith("---"):
                bunt.append(f"[red]{escape(z)}[/]")
            elif z.startswith("@@"):
                bunt.append(f"[cyan]{escape(z)}[/]")
            else:
                bunt.append(f"[dim]{escape(z)}[/]")
        kopf = f"+{plus} Zeilen neu, −{minus} Zeilen weg"
        return Ergebnis(kopf + "\n" + "\n".join(diff), markup=f"[b]{kopf}[/]\n\n" + "\n".join(bunt))
