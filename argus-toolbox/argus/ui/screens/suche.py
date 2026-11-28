"""Suche über alle Werkzeuge (Strg+F)."""
from __future__ import annotations

from rich.markup import escape
from textual.app import ComposeResult
from textual.containers import Vertical
from textual.screen import ModalScreen
from textual.widgets import Input, OptionList, Static
from textual.widgets.option_list import Option

from argus.core.i18n import t
from argus.core.kategorien import NACH_ID


def finde(werkzeuge, suchtext: str):
    worte = suchtext.lower().split()
    if not worte:
        return list(werkzeuge)
    treffer = []
    for w in werkzeuge:
        heu = f"{w.name} {w.beschreibung} {NACH_ID[w.kategorie].de} {w.hilfe}".lower()
        if all(x in heu for x in worte):
            treffer.append(w)
    return treffer


class SucheScreen(ModalScreen):
    BINDINGS = [("escape", "app.pop_screen", "Schließen")]

    def compose(self) -> ComposeResult:
        sp = self.app.cfg.sprache
        with Vertical(id="such-box"):
            yield Static(f"[b]{t('suche_titel', sp)}[/]  [dim]{t('suche_hilfe', sp)}[/]", classes="farbig")
            yield Input(placeholder=t("suche_platzhalter", sp), id="such-feld")
            yield OptionList(id="such-liste")

    def on_mount(self) -> None:
        self.fuelle("")
        self.query_one("#such-feld").focus()

    def fuelle(self, text: str) -> None:
        liste = self.query_one("#such-liste", OptionList)
        liste.clear_options()
        self.treffer = finde(self.app.werkzeuge, text)
        for i, w in enumerate(self.treffer):
            stern = " ★" if w.vip else ""
            liste.add_option(Option(escape(f"{w.kategorie}·{w.nr:02d}  {w.name}{stern}  —  {w.beschreibung}"), id=str(i)))
        if self.treffer:
            liste.highlighted = 0

    def on_input_changed(self, event: Input.Changed) -> None:
        self.fuelle(event.value)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        liste = self.query_one("#such-liste", OptionList)
        if self.treffer and liste.highlighted is not None:
            self.oeffne(self.treffer[liste.highlighted])

    def on_key(self, event) -> None:
        liste = self.query_one("#such-liste", OptionList)
        if event.key in ("down", "up") and self.focused is self.query_one("#such-feld"):
            if event.key == "down":
                liste.action_cursor_down()
            else:
                liste.action_cursor_up()
            event.stop()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        self.oeffne(self.treffer[int(event.option.id)])

    def oeffne(self, w) -> None:
        self.app.pop_screen()
        self.app.oeffne_werkzeug(w)
