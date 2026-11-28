# Bauplan: Terminal-Toolbox „ARGUS“

Kopiere diesen ganzen Text in Claude Code. Claude Code soll das Projekt in Etappen bauen und nach jeder Etappe testen.

> **Wichtig – ich baue gerade vom iPad aus (Claude Code in der Cloud, Linux).**
> Bau trotzdem die echte Windows-Version. Teste alles, was in der Cloud geht, mit Linux und den Tests (pytest).
> Was sich nur auf meinem Windows-PC testen lässt, bitte trotzdem fertig einbauen und in `AM-PC-TESTEN.md` auflisten, zum Beispiel:
> - Aussehen im Windows Terminal (Farben, Schrift, Auge-Intro)
> - `start.bat` und die `.exe` mit PyInstaller
> - Windows-Befehle wie `tracert` und `ping` (in der Cloud mit den Linux-Befehlen testen)
> - Ordner wie `%APPDATA%`
> - Werkzeuge, die ins Internet müssen, falls die Cloud sie blockiert
> Später am PC teste ich diese Liste durch und wir verbessern den Rest.

---

## Auftrag an Claude Code

Bau mir eine Terminal-App für Windows (läuft im Windows Terminal) mit Python 3.12 und der Bibliothek **Textual**. Sie ist eine Toolbox mit vielen kleinen Helfer-Werkzeugen, die in Kategorien sortiert sind. Optik: dunkel, Hauptfarbe Amber (Bernstein-Orange, z. B. #FF9A1F mit hellem #FFD873), großes Pixel-Logo oben in Amber-Verlauf, normale Werkzeuge in Orange, VIP-Werkzeuge in hellem Gold mit Stern.

Bitte arbeite in Etappen (siehe unten). Nach jeder Etappe: App starten, jedes neue Werkzeug einmal mit echten Beispieldaten testen und mir kurz sagen, was funktioniert.

### Aufbau & Bedienung
- **Intro:** kurze Matrix-Regen-Animation mit Logo, mit Enter überspringbar.
- **Erster Start:** Einrichtung mit Sprache (Deutsch/Englisch), Benutzername und Farbschema (Standard: Amber, dazu z. B. Cyan, Grün, Rot). Gespeichert in `%APPDATA%/argus/config.json`.
- **Home-Seite** mit Kacheln: Gesamtkatalog, Profil & Aussehen, Neuigkeiten (Changelog), Über (Version + Diagnose: Python-Version, Internet erreichbar?), VIP-Bereich.
- **Obere Leiste** mit Kategorie-Tabs, Suche mit Strg+F über alle Werkzeuge.
- **Kachel-Raster** pro Kategorie, rechts eine Info-Spalte zum markierten Werkzeug mit dem Button „Modul öffnen“.
- **Untere Leiste:** Strg+F Suche · F4 Aussehen · F7 Animationen an/aus · Strg+C Beenden · Uhr · VIP-Status.
- Jedes Werkzeug öffnet eine eigene Ansicht: Eingabefeld(er) → Ergebnis schön formatiert → Button „Ergebnis kopieren“.
- Alles mit Maus **und** Tastatur bedienbar (Pfeiltasten, Enter, Esc = zurück).

### VIP-System
- Kategorien 05–09 sind VIP. Ohne Schlüssel: Kacheln grau mit Schloss, beim Öffnen kommt der Hinweis „VIP-Schlüssel nötig“.
- Schlüssel-Format `ARG-XXXX-XXXX-XXXX`. Prüfung offline per HMAC-SHA256 mit einem geheimen Wert in `keys/secret.txt` (steht in `.gitignore`).
- Extra-Skript `tools/keygen.py` erzeugt gültige Schlüssel.
- Wenn ein Schlüssel aktiv ist, steht oben „VIP ON“ in Gold.
- Hinweis an mich: Das ist eine Spielerei, kein echter Kopierschutz. Wer den Code hat, kann es umgehen.

### Projekt-Struktur
- `argus/` mit `app.py`, `ui/`, `modules/<kategorie>/<werkzeug>.py`.
- Jedes Werkzeug ist eine Klasse mit `name`, `beschreibung`, `kategorie`, `vip` und `run(eingaben) -> ergebnis`. Neue Werkzeuge lassen sich so leicht ergänzen.
- Für jedes Werkzeug einen Test in `tests/` (pytest). Netzwerk-Werkzeuge bekommen Tests mit festen Beispielantworten, damit sie auch offline durchlaufen.
- `requirements.txt`, `README.md` (Installation + Start), `start.bat` zum Doppelklicken.
- Am Ende optional mit PyInstaller als `.exe` bauen.

---

## Werkzeuge

### 01 Data & Formats (frei, 13 Werkzeuge)
1. JSON Pretty: JSON prüfen und schön formatieren
2. JSON Minify: JSON auf eine Zeile packen
3. JWT Decode: Header und Inhalt eines JWT anzeigen, ohne die Signatur zu prüfen (deutlich so anzeigen)
4. URL Decode / Encode
5. Hex Decode / Encode zu UTF-8-Text
6. HTML Unescape / Escape
7. Base64 Decode / Encode
8. CSV → JSON und JSON → CSV
9. YAML ↔ JSON
10. Zeichen-, Wort- und Zeilenzähler
11. Regex-Tester (Muster + Text → Treffer markiert)
12. XML Pretty: XML prüfen und schön formatieren
13. Timestamp Finder: Zeitangaben in einem Text finden und in lesbares Datum umwandeln

### 02 Network & IP (frei)
1. Meine IP: öffentliche und lokale IP anzeigen
2. DNS Lookup: A/AAAA-Einträge einer Domain
3. Traceroute: Weg zu einem Ziel (nutzt Windows `tracert`)
4. Port Scan: prüft gängige TCP-Ports. **Erlaubt sind nur** localhost, private Netze (192.168.x, 10.x, 172.16–31.x) oder Ziele, bei denen ich vorher bestätige: „Das ist mein eigenes Gerät / ich habe Erlaubnis“. Maximal 1024 Ports, mit kleiner Pause dazwischen.
5. Ping Test: erreichbar? Wie schnell?
6. IP Profile: IPv4/IPv6, privat/öffentlich, Klasse
7. Subnet Calc: Netz, Maske, erste/letzte Adresse, Anzahl Hosts
8. rDNS Lookup: Name zu einer IP
9. CIDR Check: Überschneiden sich zwei Netzbereiche?

### 03 Domains & DNS (frei)
1. MX-Einträge (Mailserver)
2. TXT-Einträge (SPF, DMARC usw.)
3. NS-Einträge (Nameserver)
4. CNAME
5. Alle Einträge auf einmal
6. WHOIS / RDAP: Registrar, Erstell- und Ablaufdatum
7. SSL-Zertifikat: Aussteller, gültig bis, für welche Namen
8. Domain verfügbar? (per RDAP)

Für DNS die Bibliothek `dnspython` verwenden.

### 04 Toolbox (frei, 14 Werkzeuge)
1. URL / HTML / ROT13 / Hex umwandeln
2. Encoding & Decoding (Base32, Base64, Base85)
3. UUID v4 Generator
4. Hash-Text (MD5, SHA-1, SHA-256 eines Textes)
5. Passwort-Generator (sicher, mit `secrets`)
6. Passwort-Stärke (Schätzung, nichts wird gespeichert oder gesendet)
7. Time Convert: UTC ↔ Unix-Zeit ↔ Ortszeit
8. Dedupe Lines: doppelte Zeilen entfernen
9. Unicode Peek: Codepunkt und Name jedes Zeichens
10. Token Maker: zufällige Tokens (Hex, URL-sicher)
11. Text Compare: zwei Texte Zeile für Zeile vergleichen, Unterschiede farbig
12. URL Defang: `https://x.com` → `hxxps://x[.]com`
13. URL Refang: zurückwandeln
14. URL Cleaner: Tracking-Parameter entfernen (utm_*, fbclid, gclid usw.)

### 05 Web & Sites (VIP)
1. Site Info: Titel, Beschreibung, Meta-Tags, Server-Header
2. URL Scan: alle Links auf einer Seite (intern/extern getrennt)
3. HTTP Headers: Sicherheits-Header mit Bewertung (HSTS, CSP usw.)
4. robots.txt lesen
5. sitemap.xml lesen und URLs auflisten
6. URL Profile: URL in Teile zerlegen (Schema, Host, Pfad, Parameter)
7. HTTP Response: Statuscode, Weiterleitungen, Antwortzeit

Mit `httpx` arbeiten, eigener User-Agent „ARGUS-Toolbox“, Timeout 10 s, nur eine Seite pro Abfrage (kein Crawlen ganzer Websites).

### 06 OSINT & Research (VIP)
1. Email Recon: Hat die Domain einer E-Mail-Adresse Mailserver (MX)? Ist das Format gültig? Wegwerf-Adresse?
2. GitHub Repo: öffentliche Infos (Sterne, Sprache, letzte Änderung) per GitHub-API
3. GitHub Profile: öffentliches Profil per GitHub-API
4. Username Search: Gibt es den Namen auf 6 Plattformen (GitHub, Reddit, Twitch, YouTube, Roblox, Steam)? Nur „existiert / existiert nicht“ plus Link, keine Inhalte abspeichern.
5. Phone Recon: Land, Region, Nummerntyp (Handy/Festnetz) und ursprünglicher Netzbetreiber, offline mit der Bibliothek `phonenumbers`
6. Email Headers: eingefügte E-Mail-Header lesen (Absender-Server, Weg der Mail, SPF/DKIM-Ergebnis)

Regeln für diese Kategorie: nichts automatisch speichern, kein Verlauf, keine Personen-Profile zusammenführen. Oben in der Kategorie steht der Hinweis: „Nur öffentliche Infos. Nicht benutzen, um Personen auszuspionieren.“

### 07 Files & Media (VIP, 14 Werkzeuge)
1. EXIF Data: Foto-Metadaten (Kamera, Datum, GPS). Zusätzlich ein Button „Metadaten entfernen und Kopie speichern“.
2. Image Info: Format, Größe, Farbmodus
3. File Hash: SHA-256 (und MD5/SHA-1) einer Datei
4. ZIP Peek: Inhalt eines ZIP anzeigen, ohne zu entpacken
5. File Info: Größe, Datum, echter Dateityp (Magic Bytes)
6. File Compare: Sind zwei Dateien gleich? Bei Text: Unterschiede
7. Encoding Detect: Zeichenkodierung einer Textdatei
8. Hex Dump: die ersten Bytes als Hex-Ansicht
9. File Entropy: Entropie berechnen (Hinweis auf verschlüsselt/gepackt)
10. Secret Scan: eigene Ordner nach versehentlich gespeicherten API-Keys/Tokens durchsuchen (z. B. vor dem Hochladen auf GitHub)
11. PDF Peek: Seitenzahl, Metadaten, Text der ersten Seite
12. QR Reader: QR-Code/Barcode aus einem Bild lesen
13. Similar Images: ähnliche Bilder in einem Ordner finden (Perceptual Hash)
14. Duplicate Finder: exakt gleiche Dateien in einem Ordner finden

Bibliotheken: `Pillow`, `pypdf`, `imagehash`, `charset-normalizer`, `zxing-cpp` (oder `pyzbar`).

### 08 Discord (VIP)
1. Invite Info: Servername, Mitgliederzahl, Beschreibung zu einem öffentlichen Einladungslink (Discord-API ohne Login)
2. Snowflake Decode: Erstellungsdatum aus einer Discord-ID berechnen (offline)

### 09 Roblox (VIP, 9 Werkzeuge)
Nur öffentliche Roblox-Web-APIs, ohne Login und ohne Cookies. Maximal 1 Anfrage pro Sekunde.
1. User Lookup: Profil per Name oder ID (Anzeigename, Beschreibung)
2. Account Age: Erstelldatum und Alter des Accounts
3. Friends Count
4. Followers Count
5. Following Count
6. Group Info: Name, Besitzer, Mitglieder, Beschreibung
7. Game Info: Name, Ersteller, Besuche, aktive Spieler
8. Place → Universe: Place-ID in Universe-ID umwandeln
9. Avatar Info: getragene Items und Avatar-Bild-Link

---

## Etappen
1. Grundgerüst: Intro, Einrichtung, Home, Tabs, Kachel-Raster, Suche, Farbschemas, Werkzeug-System
2. Kategorien 01 + 04 (offline, einfach zu testen)
3. Kategorien 02 + 03
4. VIP-System + Keygen
5. Kategorien 05 + 06
6. Kategorie 07
7. Kategorien 08 + 09
8. Feinschliff: Animationen, Fehlermeldungen auf Deutsch, README, `.exe` bauen

## Allgemeine Regeln
- Fehler nie abstürzen lassen, sondern verständlich anzeigen (z. B. „Kein Internet“ oder „Domain nicht gefunden“).
- Keine Daten an fremde Server schicken, außer an die eine API, die das Werkzeug gerade braucht.
- Nichts heimlich speichern. Nur `config.json` und der VIP-Schlüssel werden gespeichert.

## Intro
Die Datei `eye_intro.py` (liegt bei) ist das Start-Intro: Ein Auge aus Buchstaben schaut herum, blinzelt, die Kamera zoomt in die Pupille, im Weltraum taucht ein Planet auf, und am Ende erscheint „ARGUS“. Lege sie nach `argus/ui/eye_intro.py` und rufe vor `app.run()` die Funktion `play_intro()` auf. Ein Tastendruck überspringt das Intro. In den Einstellungen soll man das Intro ausschalten können.

## Referenz-Bilder
Im Ordner `referenz-bilder/` liegen Screenshots von dem Tool, das ich nachbauen will. Schau sie dir **vor dem Bauen** an und orientiere dich an Aufbau und Stil: Kachel-Raster, Tabs oben, Info-Spalte rechts, untere Leiste, VIP-Kacheln mit Stern, Ersteinrichtung, Matrix-Intro.
Wichtig: Nur das Layout übernehmen. Der Name ist **ARGUS** (nicht „Syraline“), die Farbe ist **Amber** statt Lila, und das Start-Intro ist das Auge aus `eye_intro.py`.

| Bild | Zeigt |
|---|---|
| 01_intro_matrix | Matrix-Intro mit Logo (bei uns: danach kommt das Auge-Intro bzw. es wird ersetzt) |
| 02_ersteinrichtung | Einrichtung beim ersten Start (Sprache, Name, Farbschema) |
| 03_home | Home-Seite mit 5 Kacheln und „Enter“-Button |
| 04_toolbox_kategorie | Kategorie-Ansicht Toolbox (Tabs, Kacheln, Scrollbalken) |
| 05_network_kategorie | Kategorie-Ansicht Network & IP |
| 06_vip_intro | Kurzes Intro beim Freischalten des VIP-Bereichs |
| 07_data_formats_kategorie | Data & Formats, VIP aktiv („VIP ON“) |
| 08–12 | VIP-Kategorien im Vollbild: Web & Sites, OSINT, Files & Media, Discord, Roblox – mit Info-Spalte rechts und „Open Module“-Button |
