import base64
import json
from datetime import datetime, timezone

from argus.core.tool import Ergebnis, Feld, Tool, ToolFehler


def b64url(teil: str) -> bytes:
    teil = teil.strip()
    return base64.urlsafe_b64decode(teil + "=" * (-len(teil) % 4))


class JwtDecode(Tool):
    name = "JWT Decode"
    beschreibung = "Header und Inhalt eines JWT anzeigen"
    hilfe = "Die Signatur wird NICHT geprüft – nur lesen, nicht vertrauen."
    kategorie, nr = "01", 3
    felder = [Feld("jwt", "Token (xxxxx.yyyyy.zzzzz)", art="mehrzeilig")]

    def run(self, e):
        token = "".join(self.text(e, "jwt").split())
        if token.lower().startswith("bearer"):
            token = token[6:]
        teile = token.split(".")
        if len(teile) != 3:
            raise ToolFehler("Ein JWT hat drei Teile, getrennt durch Punkte.")
        try:
            header = json.loads(b64url(teile[0]))
            inhalt = json.loads(b64url(teile[1]))
        except Exception:
            raise ToolFehler("Header oder Inhalt ist kein gültiges Base64-JSON.")
        zeiten = []
        for k in ("iat", "nbf", "exp"):
            if isinstance(inhalt.get(k), (int, float)):
                dt = datetime.fromtimestamp(inhalt[k], tz=timezone.utc)
                zeiten.append(f"{k}: {dt:%Y-%m-%d %H:%M:%S} UTC")
        if isinstance(inhalt.get("exp"), (int, float)):
            abgelaufen = inhalt["exp"] < datetime.now(timezone.utc).timestamp()
            zeiten.append("→ ABGELAUFEN" if abgelaufen else "→ noch gültig (laut exp)")
        text = ("HEADER\n" + json.dumps(header, indent=2, ensure_ascii=False)
                + "\n\nINHALT (PAYLOAD)\n" + json.dumps(inhalt, indent=2, ensure_ascii=False)
                + ("\n\nZEITEN\n" + "\n".join(zeiten) if zeiten else "")
                + f"\n\nSIGNATUR (nicht geprüft)\n{teile[2] or '(leer)'}")
        return Ergebnis(text, warnung="Signatur NICHT geprüft – Inhalt kann gefälscht sein.")
