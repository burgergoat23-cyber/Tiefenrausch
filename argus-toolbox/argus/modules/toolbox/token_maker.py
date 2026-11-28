import secrets

from argus.core.tool import Feld, Tool, ToolFehler


class TokenMaker(Tool):
    name = "Token Maker"
    beschreibung = "Zufällige Tokens (Hex, URL-sicher)"
    kategorie, nr = "04", 10
    felder = [Feld("art", "Art", art="auswahl", optionen=["Hex", "URL-sicher", "Zahlen (PIN)"], standard="Hex"),
              Feld("bytes", "Länge in Bytes (bei PIN: Ziffern)", art="zahl", standard=32),
              Feld("anzahl", "Anzahl", art="zahl", standard=3)]

    def run(self, e):
        n = int(e.get("bytes") or 32)
        anzahl = int(e.get("anzahl") or 1)
        if not 4 <= n <= 256 or not 1 <= anzahl <= 50:
            raise ToolFehler("Länge 4–256 und Anzahl 1–50.")
        art = e.get("art")
        if art == "Hex":
            f = lambda: secrets.token_hex(n)
        elif art == "URL-sicher":
            f = lambda: secrets.token_urlsafe(n)
        else:
            f = lambda: "".join(secrets.choice("0123456789") for _ in range(n))
        return "\n".join(f() for _ in range(anzahl))
