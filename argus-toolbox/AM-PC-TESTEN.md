# Am Windows-PC testen

**Tipp:** Erst `start.bat`, dann alles der Reihe nach. Ganz unten: die .exe.

Gebaut wurde in der Cloud (Linux). Diese Punkte gehen nur am echten Windows-PC.
Einfach der Reihe nach abhaken; was nicht klappt, mit Foto/Screenshot melden.

## Etappe 1 + 2

- [ ] `start.bat` doppelklicken → installiert beim ersten Mal und startet ARGUS
- [ ] **Auge-Intro** läuft flüssig, Farben stimmen, **eine Taste überspringt** es
- [ ] Intro im Profil (F4) ausschalten → beim nächsten Start kein Intro mehr
- [ ] Ersteinrichtung: Sprache, Name, Farbschema → wird gespeichert in `%APPDATA%\argus\config.json`
      (im Explorer oben `%APPDATA%\argus` eintippen)
- [ ] Aussehen im **Windows Terminal**: Logo als sauberer Block (keine Lücken), Amber-Farben, Rahmen
- [ ] Farbschemas Cyan / Grün / Rot wechseln (F4) – alles färbt sich sofort um
- [ ] Maus: Kachel anklicken markiert, zweiter Klick öffnet; Tabs oben anklickbar
- [ ] Tastatur: Pfeiltasten, Enter, Esc, Bild↑/Bild↓, Ziffern 0–9, Strg+F, F4, F7, Strg+C
- [ ] **„Ergebnis kopieren“** → mit Strg+V z. B. in Notepad einfügen (Umlaute ok?)
- [ ] Kleines Fenster: Tabs kürzen sich, Kacheln rutschen in weniger Spalten
- [ ] Emoji 🔒 wird angezeigt (sonst sagen – dann ersetze ich es durch ein normales Zeichen)

## Etappe 3 – Network & DNS (in der Cloud gab es kein Internet, nur Test-Attrappen)

- [ ] **Meine IP**: öffentliche IP stimmt (z. B. mit einer „Wie ist meine IP“-Webseite vergleichen)
- [ ] **DNS Lookup** `google.com` → A- und AAAA-Einträge
- [ ] **Traceroute** `1.1.1.1` → Windows-`tracert` läuft, Sprünge werden angezeigt (dauert bis 1 Min.)
- [ ] **Ping Test** `1.1.1.1` → Zeiten in ms (deutsches Windows: „Zeit=12ms“ wird erkannt)
- [ ] **Port Scan** `127.0.0.1` und deine Router-IP (z. B. `192.168.178.1`) → offene Ports;
      `8.8.8.8` ohne Schalter → wird abgelehnt
- [ ] Windows-Firewall fragt evtl. nach Erlaubnis für Python → „Zulassen“ (nur privates Netz)
- [ ] **rDNS** `8.8.8.8` → `dns.google`
- [ ] **MX / TXT / NS / CNAME / Alle Einträge** mit `gmail.com` bzw. `www.github.com`
- [ ] **WHOIS / RDAP** `google.com` → Registrar und Datum; **Domain verfügbar?** mit einem Fantasienamen → „frei“
- [ ] **SSL-Zertifikat** `github.com` → Aussteller und Ablaufdatum
- [ ] Ohne Internet (WLAN aus): verständliche Meldung statt Absturz

## Etappe 4 – VIP

- [ ] `.venv\Scripts\python tools\keygen.py` → legt `keys\secret.txt` an und zeigt einen Schlüssel
- [ ] VIP ZONE → Schlüssel einfügen (Strg+V) → Gold-Intro läuft, oben steht **◆ VIP ON ◆**
- [ ] VIP-Kategorien 05–09 sind danach nicht mehr grau (Werkzeuge folgen in Etappe 5–7)
- [ ] Nach Neustart ist VIP immer noch an; „Schlüssel entfernen“ schaltet es wieder aus

## Etappe 5 – Web & Sites, OSINT (VIP nötig; in der Cloud nur mit Test-Attrappen geprüft)

- [ ] **Site Info** `wikipedia.org` → Titel, Beschreibung, Server
- [ ] **URL Scan** `example.com` → interne/externe Links
- [ ] **HTTP Headers** `github.com` → Note (sollte A oder B sein)
- [ ] **robots.txt** `google.com` und **sitemap.xml** `python.org`
- [ ] **HTTP Response** `http://github.com` → Weiterleitung 301 → https, Antwortzeit
- [ ] **Email Recon** mit deiner eigenen Adresse → Mailserver werden angezeigt
- [ ] **GitHub Repo** `python/cpython` und **GitHub Profile** `burgergoat23-cyber`
- [ ] **Username Search** mit deinem eigenen Namen → stimmen die 6 Ergebnisse?
      (Twitch, YouTube und Steam ändern ihre Seiten manchmal – falls „unklar“ oder falsch: melden)
- [ ] **Phone Recon** mit deiner Nummer (läuft offline)
- [ ] **Email Headers**: in Gmail bei einer Mail „⋮ → Original anzeigen“, Text kopieren, einfügen

## Etappe 6 – Files & Media (VIP nötig; in der Cloud mit echten Testdateien geprüft)

- [ ] **Datei ins ARGUS-Fenster ziehen** → der Pfad wird ins Feld eingefügt (Windows Terminal)
- [ ] Pfad aus dem Explorer („Als Pfad kopieren“, mit Anführungszeichen) einfügen → klappt
- [ ] **EXIF Data** mit einem Handy-Foto → Kamera, Datum, ggf. GPS;
      „Metadaten entfernen“ → Kopie `…_ohne_metadaten.jpg` liegt neben dem Original
- [ ] **QR Reader** mit einem Screenshot eines QR-Codes
- [ ] **PDF Peek** mit einer echten PDF (z. B. Rechnung)
- [ ] **Secret Scan** / **Duplicate Finder** / **Similar Images** auf einem Ordner wie `Bilder`
      (große Ordner können etwas dauern – höchstens 20.000 Dateien werden geprüft)
- [ ] Windows-Pfade mit Umlauten und Leerzeichen (z. B. `C:\Users\…\Eigene Bilder`)

## Etappe 7 – Discord & Roblox (VIP nötig; in der Cloud nur mit Test-Attrappen geprüft)

- [ ] **Invite Info** mit einem öffentlichen Einladungslink (z. B. `discord.gg/python`) → Name, Mitglieder, Online
- [ ] **Snowflake Decode**: in Discord (Einstellungen → Erweitert → Entwicklermodus an) Rechtsklick auf dich →
      „ID kopieren“ → Datum passt zu deiner Anmeldung (geht auch offline)
- [ ] **User Lookup** / **Account Age** mit deinem Roblox-Namen
- [ ] **Friends / Followers / Following Count** – Zahlen wie im Roblox-Profil?
- [ ] **Group Info** mit einer Gruppen-ID, **Game Info** mit einem Spiel-Link (z. B. aus dem Browser kopiert)
- [ ] **Place → Universe** und **Avatar Info** (Bild-Link im Browser öffnen)
- [ ] Mehrere Abfragen schnell hintereinander → kurze Pause (1 Anfrage/s), aber kein Fehler

## Etappe 8 – Feinschliff & .exe

- [ ] Fenster klein ziehen → oben erscheint eine schmale Kopfzeile statt des großen Logos, nichts überlappt
- [ ] F4 → Sprache „English“ → Oberfläche englisch (Werkzeug-Texte bleiben Deutsch)
- [ ] **`build_exe.bat`** doppelklicken → am Ende „Selbsttest bestanden ✔“
- [ ] `dist\argus.exe` doppelklicken → startet ohne Python, Intro + App wie gewohnt
- [ ] Falls Windows warnt („Unbekannter Herausgeber“) → „Weitere Informationen“ → „Trotzdem ausführen“
- [ ] VIP in der .exe: Ordner `dist\keys` liegt neben der .exe → Schlüssel funktioniert
- [ ] In der Cloud gab es nur Python 3.13 – bitte mit **Python 3.12** prüfen (`py -3.12 --version`)

## Version 1.1

- [ ] ARGUS mit Strg+C beenden → das Auge zoomt aus der Pupille heraus und schließt sich (Taste = überspringen)
- [ ] Im Profil (F4) „Auge-Animation“ ausschalten → weder Intro noch Abschied
- [ ] Werkzeuge zeigen oben „Wofür ist das?“ – verständlich?
