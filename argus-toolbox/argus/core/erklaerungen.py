"""Einfache Erklärungen für Einsteiger: Wofür ist eine Kategorie / ein Werkzeug da?

Schlüssel = Klassenname des Werkzeugs. Ein Test prüft, dass jedes Werkzeug hier steht.
"""

KATEGORIEN = {
    "01": "Daten umwandeln und lesbar machen. Programme speichern Daten oft in Formaten wie JSON, CSV oder "
          "Base64 – hier kannst du sie prüfen, schön formatieren oder in ein anderes Format umwandeln.",
    "02": "Alles rund ums Netzwerk: Welche Adresse hat mein Rechner? Ist ein Server erreichbar? Welche "
          "Türen (Ports) sind an meinem eigenen Gerät offen? Und Rechenhilfen für IP-Adressen.",
    "03": "Jede Webseite hat einen Namen (Domain) wie example.com. Dahinter stehen Einträge im „Telefonbuch "
          "des Internets“ (DNS). Hier liest du sie aus: Mailserver, Inhaber-Daten, Zertifikate.",
    "04": "Kleine Alltagshelfer: Passwörter erzeugen und prüfen, Zeiten umrechnen, Texte vergleichen, "
          "Links entschärfen oder von Werbe-Trackern befreien.",
    "05": "Webseiten von außen untersuchen: Was steht im Kopf der Seite, welche Links gibt es, wie gut ist "
          "sie geschützt? Es wird immer nur eine einzige Seite gelesen.",
    "06": "Öffentlich sichtbare Infos nachschlagen (OSINT = „Open Source Intelligence“). Zum Beispiel: "
          "Ist diese Mail echt oder gefälscht? Wem gehört dieses GitHub-Projekt?",
    "07": "Dateien auf deinem PC untersuchen: Was verrät ein Foto? Ist diese Datei wirklich ein Bild? "
          "Habe ich doppelte Dateien? Stehen Passwörter in meinem Code?",
    "08": "Infos zu Discord: Wie groß ist ein Server hinter einem Einladungslink? Wann wurde ein Konto "
          "oder eine Nachricht erstellt?",
    "09": "Öffentliche Infos zu Roblox-Konten, Gruppen und Spielen – ohne Login. Praktisch, um z. B. "
          "vor einem Tausch zu prüfen, wie alt ein Konto ist.",
}

WOFUER = {
    # 01 Data & Formats
    "JsonPretty": "JSON ist ein Textformat, in dem Programme Daten speichern. Oft steht alles in einer langen Zeile. "
                  "Dieses Werkzeug prüft, ob das JSON gültig ist, und rückt es übersichtlich ein.",
    "JsonMinify": "Das Gegenteil von „JSON Pretty“: Alle Leerzeichen und Zeilenumbrüche fliegen raus. "
                  "So wird das JSON kürzer, z. B. zum Einfügen in ein Programm.",
    "JwtDecode": "Ein JWT ist ein „Eintrittsausweis“, den viele Webseiten nach dem Login vergeben. "
                 "Er sieht aus wie Buchstabensalat, enthält aber lesbare Infos (wer, bis wann gültig). Hier siehst du sie.",
    "UrlCodec": "In Internet-Adressen dürfen keine Leerzeichen oder Umlaute stehen – sie werden zu %20, %C3%BC usw. "
                "Hier wandelst du hin und zurück.",
    "HexCodec": "Hex schreibt jedes Zeichen als zweistellige Zahl (z. B. 41 = A). Taucht oft in Programmen und "
                "Fehlermeldungen auf. Hier wird daraus wieder normaler Text – oder umgekehrt.",
    "HtmlCodec": "Webseiten schreiben Sonderzeichen als Code, z. B. &amp;lt; für < oder &amp;euro; für €. "
                 "Hier wird daraus wieder lesbarer Text – oder umgekehrt.",
    "Base64Codec": "Base64 verpackt beliebige Daten in harmlose Buchstaben, z. B. in E-Mails. "
                   "Hier packst du Text ein oder wieder aus.",
    "CsvJson": "CSV ist eine Tabelle als Text (wie in Excel, Spalten mit ; getrennt), JSON ist das Datenformat von "
               "Programmen. Hier wandelst du zwischen beiden um.",
    "YamlJson": "YAML ist wie JSON, nur für Menschen leichter zu lesen (Einrückung statt Klammern). Wird oft für "
                "Einstellungen benutzt. Hier wandelst du hin und her.",
    "Zaehler": "Zählt Zeichen, Wörter, Zeilen und Absätze – praktisch, wenn ein Text eine bestimmte Länge "
               "haben muss (z. B. Bio, Aufsatz).",
    "RegexTester": "Ein „regulärer Ausdruck“ ist ein Suchmuster, z. B. „alle Datumsangaben“. Hier probierst du "
                   "ein Muster aus und siehst sofort, was es im Text findet.",
    "XmlPretty": "XML ist ein älteres Datenformat mit <Klammern>, ähnlich wie HTML. Dieses Werkzeug prüft es "
                 "und macht es übersichtlich.",
    "TimestampFinder": "Programme schreiben Zeiten oft als lange Zahl (Sekunden seit 1970). Dieses Werkzeug findet "
                       "solche Zeitangaben in einem Text und zeigt sie als normales Datum.",
    # 04 Toolbox
    "Umwandeln": "Mehrere einfache Umwandlungen an einem Ort: Internet-Adressen kodieren, HTML-Zeichen, Hex – "
                 "und ROT13, eine uralte „Geheimschrift“, bei der jeder Buchstabe um 13 Stellen verschoben wird.",
    "Encoding": "Base32, Base64 und Base85 sind verschiedene Arten, Daten als Buchstaben zu verpacken. "
                "Base32 sieht man z. B. bei Codes für Zwei-Faktor-Apps.",
    "UuidGen": "Eine UUID ist eine zufällige, weltweit einmalige Kennnummer. Programmierer brauchen sie z. B. "
               "als Namen für Datensätze.",
    "HashText": "Ein Hash ist ein „Fingerabdruck“ eines Textes: Gleicher Text = gleicher Hash, aber man kann den Text "
                "nicht zurückrechnen. Wird z. B. zum Prüfen von Downloads benutzt.",
    "PasswortGen": "Erzeugt starke, zufällige Passwörter. Der Zufall kommt aus einem sicheren Verfahren "
                   "des Computers – nichts wird gespeichert.",
    "PasswortStaerke": "Schätzt, wie lange ein Angreifer bräuchte, um ein Passwort zu erraten, und warnt vor "
                       "typischen Fehlern (Jahreszahl, bekannte Wörter). Läuft nur auf deinem PC.",
    "TimeConvert": "Rechnet Zeiten um: Unix-Zeit (die lange Zahl, die Computer benutzen), Weltzeit (UTC) "
                   "und deine Ortszeit.",
    "Dedupe": "Entfernt doppelte Zeilen aus einer Liste – z. B. bei einer Namensliste, in der manche "
              "mehrfach stehen.",
    "UnicodePeek": "Zeigt jedes einzelne Zeichen mit Namen und Nummer. So findest du unsichtbare Zeichen, "
                   "die manchmal in kopierten Texten versteckt sind.",
    "TokenMaker": "Erzeugt zufällige Zeichenfolgen („Tokens“), z. B. als geheimen Schlüssel für ein eigenes "
                  "Programm oder als PIN.",
    "TextCompare": "Vergleicht zwei Texte Zeile für Zeile: Grün = neu dazugekommen, Rot = weggefallen.",
    "UrlDefang": "Macht gefährliche Links „unklickbar“, z. B. https → hxxps und . → [.]. So kann man einen "
                 "verdächtigen Link gefahrlos weiterschicken.",
    "UrlRefang": "Das Gegenteil von „URL Defang“: Macht aus einem entschärften Link wieder einen normalen.",
    "UrlCleaner": "Viele Links enthalten Tracking-Anhänge (utm_…, fbclid …), mit denen Firmen verfolgen, woher du "
                  "kommst. Dieses Werkzeug entfernt sie – der Link funktioniert trotzdem.",
    # 02 Network & IP
    "MeineIp": "Jedes Gerät hat eine Adresse im Heimnetz (lokal) und dein Router eine Adresse im Internet "
               "(öffentlich). Hier siehst du beide.",
    "DnsLookup": "Computer finden Webseiten über Zahlen-Adressen (IP). Das „Telefonbuch“ DNS übersetzt den "
                 "Namen in diese Zahlen. Hier schlägst du nach, welche IP zu einem Namen gehört.",
    "Traceroute": "Zeigt den Weg, den deine Daten durchs Internet nehmen – über welche Stationen (Router) "
                  "sie bis zum Ziel springen.",
    "PortScan": "Ein Gerät hat viele „Türen“ (Ports) für verschiedene Dienste. Hier prüfst du, welche an "
                "deinem EIGENEN Gerät offen sind. Fremde Geräte nur mit Erlaubnis!",
    "PingTest": "Schickt kurze „Hallo?“-Pakete an ein Ziel und misst, wie schnell die Antwort kommt. "
                "So siehst du, ob etwas erreichbar ist und wie schnell die Verbindung ist.",
    "IpProfile": "Erklärt eine IP-Adresse: Ist sie privat (Heimnetz) oder öffentlich (Internet)? "
                 "IPv4 oder das neuere IPv6?",
    "SubnetCalc": "Ein Netz wie 192.168.178.0/24 ist ein Adressbereich. Der Rechner zeigt, welche Adressen "
                  "dazugehören und wie viele Geräte hineinpassen.",
    "RdnsLookup": "Das Gegenteil von DNS: Zu einer Zahlen-Adresse (IP) wird der Name gesucht, "
                  "z. B. 8.8.8.8 → dns.google.",
    "CidrCheck": "Prüft, ob sich zwei Adressbereiche überschneiden – wichtig z. B. beim Einrichten von "
                 "Heimnetz und VPN.",
    # 03 Domains & DNS
    "MxEintraege": "MX-Einträge sagen, welcher Server die E-Mails einer Domain annimmt. "
                   "Ohne MX-Eintrag kann eine Domain keine Mails empfangen.",
    "TxtEintraege": "TXT-Einträge sind Notizen im DNS. Wichtig sind SPF und DMARC: Sie legen fest, wer im Namen "
                    "einer Domain Mails senden darf – Schutz gegen gefälschte Absender.",
    "NsEintraege": "NS-Einträge zeigen, welche Server für eine Domain zuständig sind – also wo ihr "
                   "„Telefonbuch-Eintrag“ verwaltet wird.",
    "CnameEintrag": "Ein CNAME ist ein Spitzname: www.example.com kann z. B. einfach auf example.com zeigen.",
    "AlleEintraege": "Holt alle wichtigen DNS-Einträge einer Domain auf einmal – ein schneller Gesamtüberblick.",
    "WhoisRdap": "Zeigt, wann eine Domain registriert wurde, wann sie abläuft und bei welcher Firma. Eine ganz "
                 "neue Domain kann ein Warnzeichen sein (z. B. bei Fake-Shops).",
    "SslZertifikat": "Das Schloss im Browser kommt von einem Zertifikat. Hier siehst du, wer es ausgestellt hat, "
                     "wie lange es gilt und für welche Namen.",
    "DomainVerfuegbar": "Prüft, ob ein Webseiten-Name noch frei ist – z. B. bevor du dir eine eigene Domain "
                        "kaufen willst.",
    # 05 Web & Sites
    "SiteInfo": "Liest den „Steckbrief“ einer Webseite: Titel, Beschreibung (das, was Google anzeigt) und "
                "welche Server-Software dahintersteckt.",
    "UrlScan": "Listet alle Links einer Seite auf – getrennt nach Links auf derselben Seite (intern) "
               "und zu fremden Seiten (extern).",
    "HttpHeaders": "Webseiten schicken unsichtbare Zusatz-Infos mit („Header“). Einige davon schützen Besucher "
                   "vor Angriffen. Hier bekommt die Seite eine Schulnote dafür.",
    "RobotsTxt": "Die robots.txt sagt Suchmaschinen, welche Bereiche einer Seite sie nicht anschauen sollen. "
                 "Hier liest du sie.",
    "SitemapXml": "Die Sitemap ist das Inhaltsverzeichnis einer Webseite für Suchmaschinen. Hier siehst du "
                  "alle Unterseiten, die darin stehen.",
    "UrlProfile": "Zerlegt eine Internet-Adresse in ihre Teile: Domain, Pfad, Parameter. Hilft, "
                  "verdächtige Links zu durchschauen (z. B. Fälschungen mit ähnlichen Buchstaben).",
    "HttpResponse": "Zeigt, was beim Aufrufen einer Adresse passiert: Antwort-Code (200 = OK, 404 = nicht "
                    "gefunden), Weiterleitungen und wie lange es dauert.",
    # 06 OSINT & Research
    "EmailRecon": "Prüft eine E-Mail-Adresse von außen: Stimmt das Format? Kann die Domain überhaupt Mails "
                  "empfangen? Ist es eine Wegwerf-Adresse? Es wird keine Mail verschickt.",
    "GithubRepo": "GitHub ist eine Plattform für Programm-Code. Hier siehst du die öffentlichen Infos zu "
                  "einem Projekt: Sterne, Sprache, letzte Änderung.",
    "GithubProfil": "Zeigt das öffentliche GitHub-Profil einer Person oder Firma: Name, Projekte, Follower.",
    "UsernameSearch": "Prüft, ob es einen Benutzernamen auf 6 bekannten Plattformen gibt. Gut, um zu sehen, "
                      "ob ein Wunschname noch frei ist. Gleicher Name heißt nicht gleiche Person!",
    "PhoneRecon": "Liest aus einer Telefonnummer ab, aus welchem Land und welcher Region sie stammt und ob es "
                  "ein Handy oder Festnetz ist. Läuft komplett ohne Internet.",
    "EmailHeaders": "Jede Mail hat einen unsichtbaren „Briefumschlag“ mit Absender-Servern und Prüfungen. "
                    "Hier liest du ihn – so erkennst du gefälschte Mails (Phishing).",
    # 07 Files & Media
    "ExifDaten": "Handyfotos speichern versteckte Infos: Kamera, Datum – und oft den genauen Ort (GPS)! "
                 "Hier siehst du sie und kannst eine Kopie ohne diese Infos speichern, bevor du ein Foto teilst.",
    "ImageInfo": "Zeigt technische Daten eines Bildes: Format, Größe in Pixeln, Farbmodus, Dateigröße.",
    "FileHash": "Berechnet den „Fingerabdruck“ einer Datei. Viele Download-Seiten nennen ihn – stimmt er überein, "
                "ist die Datei echt und unverändert.",
    "ZipPeek": "Schaut in ein ZIP-Archiv, ohne es zu entpacken. Warnt vor gefährlichen Dateien darin "
               "(z. B. Programme, die sich als Rechnung tarnen).",
    "FileInfo": "Erkennt den ECHTEN Dateityp an den ersten Bytes – nicht an der Endung. So fallen getarnte "
                "Programme auf, die sich z. B. „foto.jpg“ nennen.",
    "FileCompare": "Prüft, ob zwei Dateien exakt gleich sind. Bei Textdateien siehst du die Unterschiede.",
    "EncodingDetect": "Erkennt, wie Buchstaben in einer Textdatei gespeichert sind. Hilft bei kaputten Umlauten "
                      "wie „Ã¤“ statt „ä“.",
    "HexDump": "Zeigt das „Innere“ einer Datei als Zahlen. Für Neugierige: So sieht eine Datei für den "
               "Computer wirklich aus.",
    "FileEntropy": "Misst, wie „zufällig“ der Inhalt einer Datei ist. Sehr hohe Werte heißen: gepackt "
                   "(ZIP, JPG) oder verschlüsselt.",
    "SecretScan": "Durchsucht einen Ordner nach versehentlich gespeicherten Passwörtern oder Zugangs-Schlüsseln – "
                  "wichtig, bevor man Code auf GitHub hochlädt.",
    "PdfPeek": "Zeigt Infos zu einer PDF-Datei: Seitenzahl, Autor, mit welchem Programm sie erstellt wurde, "
               "und den Text der ersten Seite.",
    "QrReader": "Liest einen QR-Code oder Barcode aus einem Bild (z. B. Screenshot) – ohne den Link "
                "automatisch zu öffnen. So kannst du erst prüfen, wohin er führt.",
    "SimilarImages": "Findet Bilder in einem Ordner, die gleich aussehen – auch wenn eins verkleinert oder "
                     "leicht verändert ist.",
    "DuplicateFinder": "Findet Dateien, die exakt doppelt vorhanden sind, und zeigt, wie viel Platz sie "
                       "verschwenden. Es wird nichts gelöscht.",
    # 08 Discord
    "InviteInfo": "Zeigt, welcher Server hinter einem Discord-Einladungslink steckt und wie viele Mitglieder "
                  "er hat – ohne dass du beitrittst.",
    "SnowflakeDecode": "Jede Discord-ID (von Nutzern, Servern, Nachrichten) enthält versteckt das Datum, an dem "
                       "sie erstellt wurde. Hier wird es ausgelesen.",
    # 09 Roblox
    "UserLookup": "Zeigt das öffentliche Profil eines Roblox-Kontos: Name, Anzeigename, Beschreibung, "
                  "ob es verifiziert oder gesperrt ist.",
    "AccountAge": "Zeigt, wie alt ein Roblox-Konto ist. Ganz neue Konten sind bei Tauschangeboten oft ein "
                  "Warnzeichen.",
    "FriendsCount": "Zeigt, wie viele Freunde ein Roblox-Konto hat.",
    "FollowersCount": "Zeigt, wie viele Leute diesem Roblox-Konto folgen.",
    "FollowingCount": "Zeigt, wie vielen anderen Konten dieses Roblox-Konto selbst folgt.",
    "GroupInfo": "Zeigt Infos zu einer Roblox-Gruppe: Besitzer, Mitglieder, ob man frei beitreten kann.",
    "GameInfo": "Zeigt Infos zu einem Roblox-Spiel: wer es gemacht hat, wie oft es besucht wurde und wie "
                "viele gerade spielen.",
    "PlaceUniverse": "Roblox-Spiele haben zwei Nummern: Place-ID (steht im Link) und Universe-ID (braucht man "
                     "für manche Abfragen). Hier wird die eine in die andere umgerechnet.",
    "AvatarInfo": "Zeigt, welche Kleidung und Accessoires ein Roblox-Avatar gerade trägt, mit Links zum "
                  "Katalog und zum Avatar-Bild.",
}


def wofuer(klasse) -> str:
    return WOFUER.get(klasse.__name__, klasse.hilfe or klasse.beschreibung)
