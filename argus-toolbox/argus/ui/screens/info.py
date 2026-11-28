"""Neuigkeiten, Über (mit Diagnose) und VIP-Bereich."""
from __future__ import annotations

import platform
import socket
import sys

from textual import work
from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.widgets import Static

from argus import VERSION
from argus.core.config import config_ordner
from argus.core.i18n import t
from argus.ui.screens.basis import BasisScreen

CHANGELOG = """\
[b]v1.1.0[/]
  • Abschied: Beim Beenden zoomt das Auge aus der Pupille heraus und schließt sich
  • Jedes Werkzeug erklärt einfach, wofür es ist („Wofür ist das?“)
  • Jede Kategorie hat oben eine kurze Erklärung
  • Passwort-Stärke erkennt Wörter, Jahreszahlen und Tastaturfolgen überall im Passwort
    („Sommer2024!“ ist jetzt richtig „sehr schwach“)
  • Encoding Detect zeigt keine unzuverlässige Sprach-Vermutung mehr

[b]v1.0.0[/]  –  Etappe 8 (fertig!)
  • Kompakt-Ansicht für kleine Fenster, Fußleiste kürzt sich selbst
  • Englische Oberfläche vollständig (Werkzeug-Texte bleiben Deutsch)
  • .exe-Bau per build_exe.bat, Selbsttest:  argus --selbsttest
  • Absturz-Protokoll statt Fehler-Kauderwelsch
  • Ähnliche Bilder ohne SciPy (kleinere .exe)

[b]v0.7.0[/]  –  Etappe 7
  • Kategorie 08 Discord: Invite Info, Snowflake Decode (VIP)
  • Kategorie 09 Roblox: 9 Werkzeuge, öffentliche APIs, max. 1 Anfrage/s (VIP)
  • Damit sind alle 82 Werkzeuge aus dem Bauplan eingebaut

[b]v0.6.0[/]  –  Etappe 6
  • Kategorie 07 Files & Media: 14 Werkzeuge (VIP), laufen komplett offline

[b]v0.5.0[/]  –  Etappe 5
  • Kategorie 05 Web & Sites: 7 Werkzeuge (VIP)
  • Kategorie 06 OSINT & Research: 6 Werkzeuge (VIP)

[b]v0.4.0[/]  –  Etappe 4
  • VIP-System: Schlüssel ARG-XXXX-XXXX-XXXX (offline geprüft), Keygen-Skript
  • VIP-Intro beim Freischalten, „VIP ON“ in Gold

[b]v0.3.0[/]  –  Etappe 3
  • Kategorie 02 Network & IP: 9 Werkzeuge
  • Kategorie 03 Domains & DNS: 8 Werkzeuge

[b]v0.2.0[/]  –  Etappe 2
  • Kategorie 01 Data & Formats: 13 Werkzeuge
  • Kategorie 04 Toolbox: 14 Werkzeuge

[b]v0.1.0[/]  –  Etappe 1
  • Grundgerüst: Auge-Intro, Ersteinrichtung, Home, Tabs, Kachel-Raster
  • Suche (Strg+F), Farbschemas (F4), Animationen an/aus (F7)
  • Werkzeug-System: jedes Werkzeug ist eine eigene kleine Klasse
"""


class TextScreen(BasisScreen):
    TITEL = ""

    def compose(self) -> ComposeResult:
        yield from self.kopf()
        with VerticalScroll(id="werkzeug"):
            yield Static(self.TITEL, classes="titel farbig")
            yield Static(self.inhalt(), id="text-inhalt")
        yield from self.fuss()

    def inhalt(self) -> str:
        return ""


class NeuigkeitenScreen(TextScreen):
    @property
    def TITEL(self):  # noqa: N802
        sp = self.app.cfg.sprache
        return f"[b]03 / {t('neu', sp)}[/]\n[dim]{t('neu_titel', sp)}[/]"

    def inhalt(self) -> str:
        return CHANGELOG


class UeberScreen(TextScreen):
    @property
    def TITEL(self):  # noqa: N802
        sp = self.app.cfg.sprache
        return f"[b]04 / {t('ueber', sp)}[/]\n[dim]{t('ueber_titel', sp)}[/]"

    def inhalt(self) -> str:
        return (
            f"[b]ARGUS[/] Version {VERSION}\n"
            f"Python        {sys.version.split()[0]}\n"
            f"System        {platform.system()} {platform.release()}\n"
            f"Werkzeuge     {len(self.app.werkzeuge)}\n"
            f"Einstellungen {config_ordner() / 'config.json'}\n"
            f"{t('internet', self.app.cfg.sprache):<14}[dim]{t('pruefe', self.app.cfg.sprache)}[/]"
        )

    def on_mount(self) -> None:
        self.pruefe()

    @work(thread=True)
    def pruefe(self) -> None:
        try:
            socket.create_connection(("1.1.1.1", 443), timeout=3).close()
            ok = f"[green]{t('erreichbar', self.app.cfg.sprache)}[/]"
        except OSError:
            ok = f"[red]{t('nicht_erreichbar', self.app.cfg.sprache)}[/]"
        text = self.inhalt().replace(f"[dim]{t('pruefe', self.app.cfg.sprache)}[/]", ok)
        self.app.call_from_thread(self.query_one("#text-inhalt", Static).update, text)
