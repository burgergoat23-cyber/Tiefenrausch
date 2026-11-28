"""Gemeinsame Teile aller Hauptseiten."""
from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Grid
from textual.screen import Screen

from argus.ui.widgets import Fuss, Kachel, Kopf, Tabs


class BasisScreen(Screen):
    TAB = "home"
    BINDINGS = [
        Binding("escape", "zurueck", "Zurück", show=False),
        Binding("pageup", "tab_wechsel(-1)", show=False, priority=True),
        Binding("pagedown", "tab_wechsel(1)", show=False, priority=True),
    ]

    def on_resize(self, event) -> None:
        w, h = event.size.width, event.size.height
        self.set_class(w < 104, "schmal")
        self.set_class(h < 34, "flach")

    def kopf(self) -> ComposeResult:
        yield Kopf(id="kopf")
        yield Tabs(self.TAB, id="tabs")

    def fuss(self) -> ComposeResult:
        yield Fuss(id="fuss")

    def on_key(self, event) -> None:
        # Ziffern 0–9 wechseln den Tab (nicht während man tippt)
        from textual.widgets import Input, TextArea

        if event.character and event.character.isdigit() and not isinstance(self.focused, (Input, TextArea)):
            ziel = "home" if event.character == "0" else f"0{event.character}"
            event.stop()
            self.app.action_tab(ziel)

    def action_zurueck(self) -> None:
        if len(self.app.screen_stack) > 2:
            self.app.pop_screen()

    def action_tab_wechsel(self, d: int) -> None:
        reihe = ["home"] + [f"{i:02d}" for i in range(1, 10)]
        i = reihe.index(self.TAB) if self.TAB in reihe else 0
        self.app.action_tab(reihe[(i + d) % len(reihe)])

    def neu_zeichnen(self) -> None:
        for w in self.query("Kachel, Tabs, Fuss, VipBadge, ProfilBox, Logo, Leiste, .farbig"):
            w.refresh()


class RasterMixin:
    """Pfeiltasten-Navigation im Kachel-Raster + passende Spaltenzahl."""

    KACHEL_BREITE = 34

    def raster(self) -> Grid:
        return self.query_one("#raster", Grid)  # type: ignore[attr-defined]

    def spalten(self) -> int:
        try:
            breite = self.raster().size.width or self.size.width  # type: ignore[attr-defined]
        except Exception:
            breite = 120
        return max(1, breite // self.KACHEL_BREITE)

    def on_resize(self, event) -> None:
        self.call_after_refresh(self._spalten_setzen)

    def _spalten_setzen(self) -> None:
        try:
            self.raster().styles.grid_size_columns = self.spalten()
        except Exception:
            pass

    def kacheln(self) -> list[Kachel]:
        return list(self.raster().query(Kachel))

    def bewege(self, dx: int, dy: int) -> None:
        k = self.kacheln()
        if not k:
            return
        fokus = self.focused  # type: ignore[attr-defined]
        i = k.index(fokus) if fokus in k else -1
        if i < 0:
            k[0].focus()
            return
        n = i + dx + dy * self.spalten()
        if 0 <= n < len(k):
            k[n].focus()
            k[n].scroll_visible()

    def key_left(self) -> None:
        self.bewege(-1, 0)

    def key_right(self) -> None:
        self.bewege(1, 0)

    def key_up(self) -> None:
        self.bewege(0, -1)

    def key_down(self) -> None:
        self.bewege(0, 1)
