# ARGUS – private Terminal-Toolbox

Viele kleine Helfer-Werkzeuge in einer Terminal-App (Python 3.12 + Textual), dunkel mit Amber-Farben.

## Installation (Windows)

1. **Python 3.12** von <https://www.python.org/downloads/> installieren
   (beim Installieren das Häkchen **„Add python.exe to PATH“** setzen).
2. Diesen Ordner `argus-toolbox` irgendwohin kopieren.
3. **`start.bat` doppelklicken.** Beim ersten Mal installiert es alles Nötige (dauert 1–2 Minuten).

Am schönsten im **Windows Terminal** (Schrift z. B. „Cascadia Mono“, Fenster groß oder Vollbild).

## Start von Hand

```bat
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python -m argus            :: mit Intro
.venv\Scripts\python -m argus --kein-intro
```

## Bedienung

| Taste | Wirkung |
|---|---|
| Pfeiltasten | Kachel wählen |
| Enter | Kachel/Modul öffnen, Werkzeug ausführen |
| Esc | zurück |
| Bild↑ / Bild↓, 0–9 | Kategorie wechseln (0 = Home) |
| Strg+F | alle Werkzeuge durchsuchen |
| Strg+R / F5 | Werkzeug ausführen (auch in mehrzeiligen Feldern) |
| F4 | Profil & Aussehen (Name, Sprache, Farbschema, Intro an/aus) |
| F7 | Animationen an/aus |
| Strg+C | beenden |

Alles geht auch mit der Maus: Klick markiert, zweiter Klick öffnet.

Einstellungen liegen in `%APPDATA%\argus\config.json`. Sonst wird nichts gespeichert.

## Tests

```bash
pip install -r requirements.txt
python -m pytest
```

## Neues Werkzeug hinzufügen

Datei in `argus/modules/<kategorie>/` anlegen:

```python
from argus.core.tool import Feld, Tool

class Rueckwaerts(Tool):
    name = "Rückwärts"
    beschreibung = "Text rückwärts schreiben"
    kategorie, nr = "04", 15
    felder = [Feld("text", "Text", art="mehrzeilig")]

    def run(self, e):
        return self.text(e, "text")[::-1]
```

Das Werkzeug erscheint automatisch in der App. Danach `python tools/modulliste.py` ausführen
(wichtig für die .exe) und einen Test in `tests/` schreiben.

## VIP-Schlüssel

```bat
.venv\Scripts\python tools\keygen.py        :: 1 Schlüssel (legt beim 1. Mal keys\secret.txt an)
.venv\Scripts\python tools\keygen.py 5      :: 5 Schlüssel
```

Schlüssel in ARGUS oben links bei **VIP ZONE** eingeben. Sie gelten nur dort, wo dieselbe
`keys\secret.txt` liegt (bei der .exe: Ordner `keys` neben die .exe legen).
Die Datei `keys\secret.txt` nie hochladen – sie steht in `.gitignore`.
Das ist eine Spielerei, kein echter Kopierschutz.

## .exe bauen (optional)

1. Einmal `start.bat` ausführen (richtet alles ein).
2. **`build_exe.bat` doppelklicken.** Dauert ein paar Minuten.
3. Fertig ist `dist\argus.exe` (ca. 50–60 MB). Am Ende läuft automatisch ein Selbsttest.

Die .exe braucht kein installiertes Python. Für VIP den Ordner `dist\keys` neben der .exe lassen.
Selbsttest jederzeit: `argus.exe --selbsttest` · Version: `argus.exe --version`

Hinweis: Windows Defender/SmartScreen warnt manchmal bei selbst gebauten .exe-Dateien
(„Unbekannter Herausgeber“) → „Weitere Informationen“ → „Trotzdem ausführen“.

## Wenn etwas schiefgeht

Bei einem Absturz zeigt ARGUS eine kurze Meldung und schreibt die Details nach
`%APPDATA%\argus\absturz.log` – diese Datei mitschicken.

## Sprache

Die Oberfläche gibt es auf Deutsch und Englisch (F4). Werkzeug-Beschreibungen und Ergebnisse sind Deutsch.

## Stand: Version 1.0.0 – alle 8 Etappen fertig

82 Werkzeuge in 9 Kategorien, 119 automatische Tests.
Bauplan: `docs/toolbox-bauplan.md` · Am PC zu prüfen: `AM-PC-TESTEN.md`

- [x] Etappe 1 – Grundgerüst
- [x] Etappe 2 – 01 Data & Formats (13) + 04 Toolbox (14)
- [x] Etappe 3 – 02 Network & IP (9) + 03 Domains & DNS (8)
- [x] Etappe 4 – VIP-System + Keygen
- [x] Etappe 5 – 05 Web & Sites (7) + 06 OSINT & Research (6)
- [x] Etappe 6 – 07 Files & Media (14)
- [x] Etappe 7 – 08 Discord (2) + 09 Roblox (9)
- [x] Etappe 8 – Feinschliff, Kompakt-Ansicht, Englisch, .exe
