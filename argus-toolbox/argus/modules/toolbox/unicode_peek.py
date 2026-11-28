import unicodedata

from argus.core.tool import Feld, Tool


class UnicodePeek(Tool):
    name = "Unicode Peek"
    beschreibung = "Codepunkt und Name jedes Zeichens"
    hilfe = "Praktisch, um unsichtbare Zeichen (Zero-Width, geschützte Leerzeichen) zu finden."
    kategorie, nr = "04", 9
    felder = [Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text", pflicht=True)[:500]
        out = []
        for ch in s:
            name = unicodedata.name(ch, "")
            if not name:
                name = {"\n": "LINE FEED", "\t": "TAB", "\r": "CARRIAGE RETURN"}.get(ch, "(ohne Namen)")
            sichtbar = ch if ch.isprintable() and not ch.isspace() else "·"
            warn = "  ⚠ unsichtbar" if unicodedata.category(ch) in ("Cf", "Zs") and ch != " " else ""
            out.append(f"{sichtbar}  U+{ord(ch):04X}  {ch.encode('utf-8').hex(' '):<12} {name}{warn}")
        return "\n".join(out)
