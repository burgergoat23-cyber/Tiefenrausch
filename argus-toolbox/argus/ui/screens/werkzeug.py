"""Ansicht eines einzelnen Werkzeugs: Eingaben → Ergebnis → Kopieren."""
from __future__ import annotations

from textual import work
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Input, Label, Select, Static, Switch, TextArea

from argus.core.i18n import t
from argus.core.kategorien import NACH_ID
from argus.core.themes import GOLD, schema
from argus.core.tool import Ergebnis, Tool, ausfuehren
from argus.ui.screens.basis import BasisScreen


class WerkzeugScreen(BasisScreen):
    BINDINGS = [
        Binding("ctrl+r", "ausfuehren", "Ausführen", show=False, priority=True),
        Binding("f5", "ausfuehren", show=False),
    ]

    def __init__(self, klasse: type[Tool]) -> None:
        super().__init__()
        self.klasse = klasse
        self.tool = klasse()
        self.TAB = klasse.kategorie
        self.letztes: Ergebnis | None = None

    def compose(self) -> ComposeResult:
        sp = self.app.cfg.sprache
        k = self.klasse
        s = schema(self.app.cfg.farbschema)
        akzent = GOLD if k.vip else s.main
        yield from self.kopf()
        with VerticalScroll(id="werkzeug"):
            stern = f" [{GOLD}]★ VIP[/]" if k.vip else ""
            yield Static(
                f"[bold {akzent}]{k.kategorie} / {NACH_ID[k.kategorie].de.upper()} / {k.nr:02d}[/]\n"
                f"[bold]{k.name.upper()}[/]{stern}\n[dim]{k.beschreibung}[/]",
                classes="titel farbig",
            )
            from argus.core.erklaerungen import wofuer

            yield Static(f"[bold {akzent}]{t('wofuer', sp)}[/]\n{_esc(wofuer(k))}", id="wofuer")
            if k.hilfe and k.hilfe != wofuer(k):
                yield Static(f"[b]{t('tipp', sp)}:[/] {_esc(k.hilfe)}", classes="hilfe")
            if t("werkzeug_hinweis", sp):
                yield Static(f"[dim]{t('werkzeug_hinweis', sp)}[/]", classes="hilfe")
            with Vertical(id="formular"):
                for f in k.felder:
                    yield Label(f.label + ("" if f.pflicht else "  " + t("optional", sp)), classes="feld-label")
                    wid = f"f_{f.key}"
                    if f.art == "mehrzeilig":
                        ta = TextArea(str(f.standard or ""), id=wid, classes="feld mehrzeilig", soft_wrap=True)
                        yield ta
                    elif f.art == "auswahl":
                        yield Select([(o, o) for o in f.optionen], value=f.standard or f.optionen[0],
                                     allow_blank=False, id=wid, classes="feld")
                    elif f.art == "schalter":
                        yield Switch(value=bool(f.standard), id=wid, classes="feld")
                    elif f.art == "zahl":
                        yield Input(str(f.standard), type="integer", id=wid, classes="feld", placeholder=f.hinweis)
                    else:
                        yield Input(str(f.standard or ""), id=wid, classes="feld", placeholder=f.hinweis)
            with Horizontal(classes="knoepfe"):
                yield Button(t("ausfuehren", sp), id="los", classes="haupt")
                for a in k.aktionen:
                    yield Button(a.label, id=f"a_{a.key}")
                yield Button(t("kopieren", sp), id="kopieren", disabled=True)
                yield Button(t("zurueck", sp), id="zurueck")
            yield Static("", id="ergebnis")
        yield from self.fuss()

    def on_mount(self) -> None:
        felder = self.query(".feld")
        if felder:
            felder.first().focus()
        if not self.klasse.felder:
            self.action_ausfuehren()

    def eingaben(self) -> dict:
        werte = {}
        for f in self.klasse.felder:
            w = self.query_one(f"#f_{f.key}")
            if isinstance(w, TextArea):
                werte[f.key] = w.text
            elif isinstance(w, Switch):
                werte[f.key] = w.value
            elif isinstance(w, Select):
                werte[f.key] = w.value
            elif isinstance(w, Input):
                werte[f.key] = w.value
        return werte

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.action_ausfuehren()

    def action_ausfuehren(self, aktion: str | None = None) -> None:
        if self.klasse.netz:
            self.query_one("#ergebnis", Static).update(f"[dim]{t('laeuft', self.app.cfg.sprache)}[/]")
        self._starte(self.eingaben(), aktion)

    @work(thread=True, exclusive=True)
    def _starte(self, eingaben: dict, aktion: str | None) -> None:
        res = ausfuehren(self.tool, eingaben, aktion)
        self.app.call_from_thread(self.zeige, res)

    def zeige(self, res: Ergebnis) -> None:
        self.letztes = res
        box = self.query_one("#ergebnis", Static)
        if res.warnung and res.text == res.warnung:
            box.update(f"[bold red]✖ {_esc(res.warnung)}[/]")
            self.query_one("#kopieren", Button).disabled = True
            box.set_class(True, "fehler")
            return
        box.set_class(False, "fehler")
        inhalt = res.markup if res.markup is not None else _esc(res.text)
        if res.warnung:
            inhalt = f"[bold {GOLD}]⚠ {_esc(res.warnung)}[/]\n\n" + inhalt
        box.update(inhalt)
        self.query_one("#kopieren", Button).disabled = not res.text

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id or ""
        if bid == "los":
            self.action_ausfuehren()
        elif bid == "kopieren" and self.letztes:
            self.app.kopiere(self.letztes.text)
        elif bid == "zurueck":
            self.app.pop_screen()
        elif bid.startswith("a_"):
            self.action_ausfuehren(bid[2:])


def _esc(text: str) -> str:
    from rich.markup import escape

    return escape(text)
