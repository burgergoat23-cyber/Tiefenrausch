import math
import re

from rich.markup import escape

from argus.core.tool import Ergebnis, Feld, Tool

HAEUFIG = {"123456", "password", "passwort", "qwerty", "hallo", "hallo123", "123456789", "12345678",
           "111111", "abc123", "iloveyou", "admin", "letmein", "welcome", "monkey", "dragon", "football",
           "master", "sommer", "schatz", "ficken", "fussball", "killer", "000000", "qwertz"}
TASTATUR = ["qwertzuiop", "asdfghjkl", "yxcvbnm", "qwertyuiop", "zxcvbnm", "1234567890"]


def schaetze(pw: str) -> tuple[float, list[str]]:
    hinweise = []
    pool = 0
    if re.search(r"[a-z]", pw): pool += 26
    if re.search(r"[A-Z]", pw): pool += 26
    if re.search(r"\d", pw): pool += 10
    if re.search(r"[^a-zA-Z\d]", pw): pool += 33
    bits = len(pw) * math.log2(pool) if pool else 0
    low = pw.lower()
    if low in HAEUFIG or re.sub(r"\d+$", "", low) in HAEUFIG:
        bits = min(bits, 10); hinweise.append("Steht auf Listen häufiger Passwörter.")
    if re.search(r"(.)\1{2,}", pw):
        bits *= 0.8; hinweise.append("Gleiche Zeichen mehrfach hintereinander.")
    for reihe in TASTATUR:
        for i in range(len(reihe) - 3):
            if reihe[i:i + 4] in low:
                bits *= 0.7; hinweise.append("Tastatur-Reihe/Zahlenfolge (z. B. qwer, 1234)."); break
        else:
            continue
        break
    if re.search(r"(19|20)\d{2}", pw):
        hinweise.append("Enthält eine Jahreszahl – leicht zu erraten.")
    if len(pw) < 12:
        hinweise.append("Kürzer als 12 Zeichen.")
    return bits, hinweise


class PasswortStaerke(Tool):
    name = "Passwort-Stärke"
    beschreibung = "Wie stark ist ein Passwort? (Schätzung)"
    hilfe = "Läuft nur auf diesem Rechner. Nichts wird gespeichert oder gesendet."
    kategorie, nr = "04", 6
    felder = [Feld("pw", "Passwort", hinweis="wird nirgends gespeichert")]

    def run(self, e):
        pw = self.text(e, "pw")
        bits, hinweise = schaetze(pw)
        stufen = [(28, "sehr schwach", "red"), (36, "schwach", "#FF6A3D"), (60, "mittel", "#FFD873"),
                  (80, "stark", "green"), (999, "sehr stark", "bright_green")]
        stufe, farbe = next((s, f) for g, s, f in stufen if bits < g)
        # Knacken offline mit 10 Mrd. Versuchen/s (halber Suchraum)
        sek = 2 ** max(bits - 1, 0) / 1e10
        zeit = _dauer(sek)
        balken = "█" * min(20, int(bits / 5)) + "░" * (20 - min(20, int(bits / 5)))
        text = f"Stärke: {stufe} (≈ {bits:.0f} Bit)\nKnackzeit (offline, schnell): {zeit}"
        if hinweise:
            text += "\n\nHinweise:\n" + "\n".join("• " + h for h in hinweise)
        markup = f"[bold {farbe}]{balken}  {stufe.upper()}[/]\n\n" + escape(text)
        return Ergebnis(text, markup=markup)


def _dauer(s: float) -> str:
    for grenze, name in [(60, "Sekunden"), (3600, "Minuten"), (86400, "Stunden"), (31557600, "Tage"),
                         (31557600 * 1000, "Jahre")]:
        if s < grenze:
            teiler = {"Sekunden": 1, "Minuten": 60, "Stunden": 3600, "Tage": 86400, "Jahre": 31557600}[name]
            return "sofort" if s < 1 else f"≈ {s / teiler:.0f} {name}"
    return "über 1000 Jahre"
