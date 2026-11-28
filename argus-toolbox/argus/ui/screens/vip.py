"""VIP-Bereich: Schlüssel eingeben/entfernen + kurzes VIP-Intro."""
from __future__ import annotations

import random
import time

from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import Screen
from textual.widgets import Button, Input, Static

from argus.core import vip
from argus.core.themes import GOLD, GOLD_DUNKEL
from argus.ui.logo import logo
from argus.ui.screens.basis import BasisScreen


class VipScreen(BasisScreen):
    def compose(self) -> ComposeResult:
        yield from self.kopf()
        with VerticalScroll(id="werkzeug"):
            yield Static(f"[bold {GOLD}]05 / VIP-BEREICH ★[/]\n[dim]Mit Schlüssel freischalten[/]", classes="titel")
            with Vertical(id="vip-box"):
                yield Static("", id="vip-status")
                yield Input(placeholder="ARG-XXXX-XXXX-XXXX", id="vip-key", max_length=24)
                with Horizontal(classes="knoepfe"):
                    yield Button("FREISCHALTEN  ★", id="vip-ok", classes="vip")
                    yield Button("SCHLÜSSEL ENTFERNEN", id="vip-weg")
                    yield Button("← ZURÜCK (Esc)", id="zurueck")
                yield Static("", id="vip-meldung")
                yield Static(
                    "[dim]Freigeschaltet werden die Kategorien 05 Web & Sites, 06 OSINT & Research, "
                    "07 Files & Media, 08 Discord und 09 Roblox.\n\n"
                    "Hinweis: Das ist eine Spielerei, kein echter Kopierschutz.[/]", classes="hilfe")
        yield from self.fuss()

    def on_mount(self) -> None:
        self.status()
        self.query_one("#vip-key").focus()

    def status(self) -> None:
        if self.app.vip_aktiv:
            k = self.app.cfg.vip_key
            text = f"[bold {GOLD}]◆ VIP ON ◆[/]  Schlüssel aktiv: {k[:8]}…{k[-4:]}"
        else:
            text = "[dim]VIP ist aus.[/] Gib deinen Schlüssel ein:"
        self.query_one("#vip-status", Static).update(text)
        self.query_one("#vip-weg", Button).display = bool(self.app.cfg.vip_key)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.freischalten()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "vip-ok":
            self.freischalten()
        elif event.button.id == "vip-weg":
            self.app.setze_vip("")
            self.query_one("#vip-meldung", Static).update("Schlüssel entfernt. VIP ist aus.")
            self.status()
            self.neu_zeichnen()
        elif event.button.id == "zurueck":
            self.action_zurueck()

    def freischalten(self) -> None:
        roh = self.query_one("#vip-key", Input).value
        key = vip.normalisiere(roh)
        if not vip.pruefe(key):
            self.query_one("#vip-meldung", Static).update(f"[bold red]✖ {vip.grund(key)}[/]")
            return
        self.app.setze_vip(key)
        self.query_one("#vip-key", Input).value = ""
        self.query_one("#vip-meldung", Static).update(f"[bold {GOLD}]★ Freigeschaltet![/]")
        self.status()
        self.neu_zeichnen()
        if self.app.cfg.animationen:
            self.app.push_screen(VipIntro())


class VipIntro(Screen):
    """Gold-Regen aus Hex-Zeichen, Logo, Ladebalken (ca. 3 s, Enter überspringt)."""

    DAUER = 3.2
    BINDINGS = [("enter", "fertig"), ("escape", "fertig"), ("space", "fertig")]

    def compose(self) -> ComposeResult:
        yield Static(id="vip-bild")

    def on_mount(self) -> None:
        self.start = time.monotonic()
        self.spalten: dict[int, float] = {}
        self.set_interval(1 / 20, self.bild)

    def on_click(self) -> None:
        self.action_fertig()

    def action_fertig(self) -> None:
        if self.is_current:
            self.app.pop_screen()

    def bild(self) -> None:
        t = time.monotonic() - self.start
        if t > self.DAUER:
            self.action_fertig()
            return
        w, h = self.size.width, self.size.height
        if w < 10 or h < 10:
            return
        raster = [[(" ", "")] * w for _ in range(h)]
        # Regen
        rnd = random.Random(int(t * 20))
        for x in range(0, w, 4):
            if x not in self.spalten:
                self.spalten[x] = random.uniform(-h, 0)
            self.spalten[x] += 0.6
            if self.spalten[x] > h + 8:
                self.spalten[x] = random.uniform(-h, 0)
            kopf = int(self.spalten[x])
            for i in range(8):
                y = kopf - i
                if 0 <= y < h:
                    farbe = "#FFF2C0" if i == 0 else GOLD if i < 3 else GOLD_DUNKEL
                    raster[y][x] = (rnd.choice("0123456789ABCDEF:."), farbe)
        # Mitte: Logo, Texte, Balken
        lg = logo("#FFF2C0", "#D9A21B", glanz=(t / self.DAUER) * 1.4 - 0.2)
        zeilen = lg.split("\n")
        lb = max(z.cell_len for z in zeilen)
        y0 = max(2, h // 2 - 5)
        out = Text(no_wrap=True)
        texte = {y0 - 2: ("[ ARGUS / PRIVATE TERMINAL ]", GOLD_DUNKEL),
                 y0 + len(zeilen) + 1: (":: INITIALISIERUNG DES VIP-BEREICHS ::", GOLD),
                 y0 + len(zeilen) + 3: ("LADE PRIVATEN KATALOG", "#F4E6D2"),
                 h - 2: ("ENTER / ÜBERSPRINGEN", GOLD_DUNKEL)}
        balken_y = y0 + len(zeilen) + 5
        for y in range(h):
            if y0 <= y < y0 + len(zeilen):
                links = max(0, (w - lb) // 2)
                out.append_text(self._zeile(raster[y][:links]))
                out.append_text(zeilen[y - y0])
                rest = w - links - zeilen[y - y0].cell_len
                out.append_text(self._zeile(raster[y][w - rest:] if rest > 0 else []))
            elif y in texte:
                txt, farbe = texte[y]
                links = max(0, (w - len(txt)) // 2)
                out.append_text(self._zeile(raster[y][:links]))
                out.append(txt, style=f"bold {farbe}")
                out.append_text(self._zeile(raster[y][links + len(txt):]))
            elif y == balken_y:
                bw = min(60, w - 10)
                voll = int(bw * min(1, t / (self.DAUER * 0.9)))
                links = (w - bw) // 2
                out.append_text(self._zeile(raster[y][:links]))
                out.append("━" * voll, style=GOLD)
                out.append("─" * (bw - voll), style="#3a2e10")
                out.append_text(self._zeile(raster[y][links + bw:]))
            else:
                out.append_text(self._zeile(raster[y]))
            if y < h - 1:
                out.append("\n")
        self.query_one("#vip-bild", Static).update(out)

    @staticmethod
    def _zeile(zellen) -> Text:
        t = Text(no_wrap=True)
        for ch, farbe in zellen:
            t.append(ch, style=farbe or None)
        return t
