from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Center, Grid, Horizontal, VerticalScroll
from textual.widgets import Button, Static

from argus.core.i18n import t
from argus.ui.screens.basis import BasisScreen, RasterMixin
from argus.ui.widgets import Kachel


class HomeScreen(RasterMixin, BasisScreen):
    TAB = "home"

    def compose(self) -> ComposeResult:
        sp = self.app.cfg.sprache
        yield from self.kopf()
        with Horizontal(classes="titelzeile"):
            yield Static(f"[b]01 / {t('home', sp)}[/]\n[dim]ARGUS · HOME HUB[/]", classes="titel farbig")
            yield Static(f"05 {t('optionen', sp)}", classes="zaehler")
        with VerticalScroll(id="inhalt"):
            with Grid(id="raster"):
                for nr, key, aktion in [
                    ("01", "katalog", "katalog"),
                    ("02", "profil", "aussehen"),
                    ("03", "neu", "neuigkeiten"),
                    ("04", "ueber", "ueber"),
                    ("05", "vip", "vip"),
                ]:
                    yield Kachel(nr, t(key, sp) + " ◆ HUB", t(key + "_d", sp), t("schnell", sp),
                                 vip=(key == "vip"), daten=aktion)
            with Center():
                yield Button(t("betreten", sp), id="betreten", classes="haupt")
        yield from self.fuss()

    def on_mount(self) -> None:
        self.query_one("#betreten").focus()

    def on_kachel_geoeffnet(self, msg: Kachel.Geoeffnet) -> None:
        getattr(self.app, f"action_{msg.kachel.daten}")()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "betreten":
            self.app.action_tab("01")
