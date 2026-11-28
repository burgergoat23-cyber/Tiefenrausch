"""Deutsch/Englisch für die Oberfläche (Werkzeug-Ergebnisse bleiben Deutsch)."""
from __future__ import annotations

TEXTE: dict[str, dict[str, str]] = {
    "willkommen": {"de": "WILLKOMMEN", "en": "WELCOME"},
    "dein_raum": {"de": "Dein Raum. Dein Stil.", "en": "Your space. Your style."},
    "gespeichert_auf": {"de": "Gespeichert auf diesem Windows-Konto.", "en": "Saved on this Windows account."},
    "sprache": {"de": "Sprache", "en": "Language"},
    "benutzername": {"de": "Benutzername", "en": "Username"},
    "farbschema": {"de": "Farbschema", "en": "Color palette"},
    "intro": {"de": "Start-Intro (Auge)", "en": "Start intro (eye)"},
    "speichern_weiter": {"de": "SPEICHERN & WEITER  →", "en": "SAVE & CONTINUE  →"},
    "home": {"de": "HOME", "en": "HOME"},
    "optionen": {"de": "OPTIONEN", "en": "OPTIONS"},
    "betreten": {"de": "ARGUS BETRETEN  ↗", "en": "ENTER ARGUS  ↗"},
    "katalog": {"de": "GESAMTKATALOG", "en": "FULL CATALOG"},
    "katalog_d": {"de": "Den ganzen Katalog erkunden", "en": "Explore the whole catalog"},
    "profil": {"de": "PROFIL & AUSSEHEN", "en": "PROFILE & APPEARANCE"},
    "profil_d": {"de": "Name, Sprache und Farben ändern", "en": "Customize the appearance"},
    "neu": {"de": "NEUIGKEITEN", "en": "WHAT'S NEW"},
    "neu_d": {"de": "Was ist neu in ARGUS", "en": "What's new in ARGUS"},
    "ueber": {"de": "ÜBER", "en": "ABOUT"},
    "ueber_d": {"de": "Version und Diagnose", "en": "Information & diagnostics"},
    "vip": {"de": "VIP-BEREICH", "en": "VIP SPACE"},
    "vip_d": {"de": "Mit Schlüssel freischalten", "en": "Activate with a license key"},
    "schnell": {"de": "HOME · SCHNELLZUGRIFF", "en": "HOME · QUICK ACCESS"},
    "scrollen": {"de": "Scrollen zum Erkunden · Enter zum Öffnen", "en": "Scroll to explore · Enter to open"},
    "module": {"de": "MODULE", "en": "MODULES"},
    "modul_fokus": {"de": "MODUL / FOKUS", "en": "MODULE / FOCUS"},
    "modul_oeffnen": {"de": "MODUL ÖFFNEN  ↗", "en": "OPEN MODULE  ↗"},
    "suche": {"de": "Suche", "en": "search"},
    "aussehen": {"de": "Aussehen", "en": "appearance"},
    "animation": {"de": "Animation", "en": "motion"},
    "beenden": {"de": "Beenden", "en": "quit"},
    "ausfuehren": {"de": "AUSFÜHREN  ▶", "en": "RUN  ▶"},
    "kopieren": {"de": "ERGEBNIS KOPIEREN", "en": "COPY RESULT"},
    "zurueck": {"de": "← ZURÜCK (Esc)", "en": "← BACK (Esc)"},
    "kopiert": {"de": "Ergebnis kopiert.", "en": "Result copied."},
    "vip_noetig": {"de": "VIP-Schlüssel nötig", "en": "VIP key required"},
    "suche_platzhalter": {"de": "Werkzeug suchen …", "en": "Search tools …"},
    "keine_treffer": {"de": "Keine Treffer.", "en": "No matches."},
}


def t(key: str, sprache: str = "de") -> str:
    eintrag = TEXTE.get(key)
    if not eintrag:
        return key
    return eintrag.get(sprache) or eintrag["de"]
