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

Das Werkzeug erscheint automatisch in der App. Dazu einen Test in `tests/` schreiben.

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

```bat
.venv\Scripts\pip install pyinstaller
.venv\Scripts\pyinstaller --onefile --name argus --collect-submodules argus.modules --collect-data textual argus\__main__.py
```

Die fertige Datei liegt dann in `dist\argus.exe`.

## Stand

Siehe `docs/toolbox-bauplan.md` (Bauplan) und `AM-PC-TESTEN.md` (was nur am Windows-PC geprüft werden kann).

- [x] Etappe 1 – Grundgerüst
- [x] Etappe 2 – Kategorien 01 Data & Formats (13) + 04 Toolbox (14)
- [x] Etappe 3 – Kategorien 02 Network & IP (9) + 03 Domains & DNS (8)
- [x] Etappe 4 – VIP-System + Keygen
- [x] Etappe 5 – Kategorien 05 Web & Sites (7) + 06 OSINT & Research (6)
- [x] Etappe 6 – Kategorie 07 Files & Media (14)
- [x] Etappe 7 – Kategorien 08 Discord (2) + 09 Roblox (9)
- [ ] Etappe 8 – Feinschliff, .exe
