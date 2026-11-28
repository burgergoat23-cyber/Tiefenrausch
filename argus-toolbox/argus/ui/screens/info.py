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
from argus.ui.screens.basis import BasisScreen

CHANGELOG = """\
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
    TITEL = "[b]03 / NEUIGKEITEN[/]\n[dim]Was ist neu in ARGUS[/]"

    def inhalt(self) -> str:
        return CHANGELOG


class UeberScreen(TextScreen):
    TITEL = "[b]04 / ÜBER[/]\n[dim]Version und Diagnose[/]"

    def inhalt(self) -> str:
        return (
            f"[b]ARGUS[/] Version {VERSION}\n"
            f"Python        {sys.version.split()[0]}\n"
            f"System        {platform.system()} {platform.release()}\n"
            f"Werkzeuge     {len(self.app.werkzeuge)}\n"
            f"Einstellungen {config_ordner() / 'config.json'}\n"
            f"Internet      [dim]wird geprüft …[/]"
        )

    def on_mount(self) -> None:
        self.pruefe()

    @work(thread=True)
    def pruefe(self) -> None:
        try:
            socket.create_connection(("1.1.1.1", 443), timeout=3).close()
            ok = "[green]erreichbar ✔[/]"
        except OSError:
            ok = "[red]nicht erreichbar ✖[/]"
        text = self.inhalt().replace("[dim]wird geprüft …[/]", ok)
        self.app.call_from_thread(self.query_one("#text-inhalt", Static).update, text)
