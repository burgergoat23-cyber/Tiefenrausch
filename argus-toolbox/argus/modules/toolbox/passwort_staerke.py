import math
import re

from rich.markup import escape

from argus.core.tool import Ergebnis, Feld, Tool

# Häufige Wörter/Muster in Passwörtern (klein geschrieben). Ein solches Wort ist für einen
# Angreifer nur ein einziger „Rateversuch“ aus einer Liste, nicht viele zufällige Buchstaben.
WOERTER = {
    "passwort", "password", "kennwort", "geheim", "secret", "hallo", "hello", "liebe", "love", "schatz",
    "sommer", "summer", "winter", "fruehling", "herbst", "sonne", "sunshine", "mama", "papa", "baby",
    "hund", "katze", "maus", "prinzessin", "princess", "fussball", "football", "soccer", "dragon",
    "monkey", "master", "shadow", "superman", "batman", "pokemon", "minecraft", "roblox", "fortnite",
    "mein", "dein", "admin", "welcome", "willkommen", "letmein", "iloveyou", "ichliebedich", "qwertz", "qwerty",
    "berlin", "hamburg", "muenchen", "koeln", "deutschland", "germany", "schalke", "bayern", "borussia",
    "test", "login", "user", "benutzer", "killer", "ficken", "freedom", "starwars", "matrix", "computer",
    "internet", "google", "apple", "samsung", "iphone", "hallo123", "abc", "asdf", "michael", "thomas",
    "andreas", "stefan", "daniel", "julia", "anna", "laura", "lisa", "lukas", "leon", "jonas",
}
TASTATUR = ["qwertzuiop", "asdfghjkl", "yxcvbnm", "qwertyuiop", "zxcvbnm", "1234567890", "0987654321"]
ERSATZ = str.maketrans({"4": "a", "@": "a", "3": "e", "1": "i", "!": "i", "0": "o", "5": "s", "$": "s", "7": "t"})


def _pool(teil: str) -> int:
    pool = 0
    if re.search(r"[a-z]", teil): pool += 26
    if re.search(r"[A-Z]", teil): pool += 26
    if re.search(r"\d", teil): pool += 10
    if re.search(r"[^a-zA-Z\d]", teil): pool += 33
    return pool or 1


def schaetze(pw: str) -> tuple[float, list[str]]:
    """Grobe Schätzung in Bit: bekannte Muster zählen wenig, nur echter Zufall zählt voll."""
    hinweise: list[str] = []
    rest = pw
    bits = 0.0
    low = pw.lower()
    leet = low.translate(ERSATZ)
    # 1) bekannte Wörter (auch mit 4→a, 3→e … verschleiert)
    for wort in sorted(WOERTER, key=len, reverse=True):
        if len(wort) < 3:
            continue
        for quelle in (low, leet):
            i = quelle.find(wort)
            if i >= 0 and rest[i:i + len(wort)].strip("\0"):
                bits += 11 + (1 if pw[i:i + len(wort)] != pw[i:i + len(wort)].lower() else 0)
                rest = rest[:i] + "\0" * len(wort) + rest[i + len(wort):]
                hinweise.append(f"Enthält ein bekanntes Wort („{pw[i:i + len(wort)]}“).")
                break
    # 2) Jahreszahlen und Datumsangaben
    for m in re.finditer(r"(19[5-9]\d|20[0-4]\d)", rest):
        bits += 7
        rest = rest[:m.start()] + "\0" * 4 + rest[m.end():]
        hinweise.append("Enthält eine Jahreszahl – leicht zu erraten.")
    # 3) Tastatur-Reihen und Zahlenfolgen
    for reihe in TASTATUR:
        for laenge in range(len(reihe), 3, -1):
            for start in range(len(reihe) - laenge + 1):
                stueck = reihe[start:start + laenge]
                i = rest.lower().find(stueck)
                if i >= 0:
                    bits += 6
                    rest = rest[:i] + "\0" * laenge + rest[i + laenge:]
                    hinweise.append(f"Tastatur-Reihe/Zahlenfolge („{stueck}“).")
                    break
    # 4) Wiederholungen
    for m in re.finditer(r"([^\0])\1{2,}", rest):
        bits += 4
        rest = rest[:m.start()] + "\0" * len(m.group(0)) + rest[m.end():]
        hinweise.append("Gleiche Zeichen mehrfach hintereinander.")
    # 5) übrige Zeichen zählen als Zufall
    zufall = rest.replace("\0", "")
    if zufall:
        bits += len(zufall) * math.log2(_pool(zufall))
    if len(pw) < 12:
        hinweise.append("Kürzer als 12 Zeichen.")
    if low in WOERTER or len(set(pw)) <= 2:
        bits = min(bits, 10)
    return bits, list(dict.fromkeys(hinweise))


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
