"""Ersteinrichtung und „Profil & Aussehen“ (gleiches Formular)."""
from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Select, Static, Switch

from argus.core.i18n import t
from argus.core.themes import SCHEMAS


class SetupScreen(ModalScreen[bool]):
    BINDINGS = [("escape", "abbrechen", "Abbrechen")]

    def __init__(self, erster_start: bool = False) -> None:
        super().__init__()
        self.erster_start = erster_start
        self.alte_farbe = ""

    def compose(self) -> ComposeResult:
        cfg = self.app.cfg
        sp = cfg.sprache
        self.alte_farbe = cfg.farbschema
        with Vertical(id="setup-box"):
            kopf = t("willkommen", sp) if self.erster_start else t("profil", sp)
            yield Static(f"A R G U S  /   [b]{kopf}[/]", classes="setup-titel farbig")
            yield Static(f"[b]{t('dein_raum', sp)}[/]\n[dim]{t('gespeichert_auf', sp)}[/]")
            with VerticalScroll(id="setup-felder"):
                yield Label(f"01  /  {t('sprache', sp)}")
                yield Select([("Deutsch", "de"), ("English", "en")], value=cfg.sprache, allow_blank=False, id="s_sprache")
                yield Label(f"02  /  {t('benutzername', sp)}")
                yield Input(cfg.name, id="s_name", max_length=20, placeholder=t("dein_name", sp))
                yield Label(f"03  /  {t('farbschema', sp)}")
                yield Select([(s.titel.upper(), k) for k, s in SCHEMAS.items()], value=cfg.farbschema,
                             allow_blank=False, id="s_farbe")
                yield Label(f"04  /  {t('intro', sp)}")
                yield Switch(value=cfg.intro, id="s_intro")
                yield Static("", id="setup-fehler")
            yield Button(t("speichern_weiter", sp), id="s_ok", classes="haupt")

    def on_mount(self) -> None:
        self.query_one("#s_name").focus()

    def on_select_changed(self, event: Select.Changed) -> None:
        # Farbe sofort als Vorschau zeigen
        if event.select.id == "s_farbe" and event.value in SCHEMAS:
            self.app.setze_farbe(str(event.value), speichern=False)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.speichern()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "s_ok":
            self.speichern()

    def speichern(self) -> None:
        name = self.query_one("#s_name", Input).value.strip()
        if not name:
            self.query_one("#setup-fehler", Static).update(f"[red]{t('name_fehlt', self.app.cfg.sprache)}[/]")
            self.query_one("#s_name").focus()
            return
        cfg = self.app.cfg
        cfg.name = name
        cfg.sprache = str(self.query_one("#s_sprache", Select).value)
        cfg.farbschema = str(self.query_one("#s_farbe", Select).value)
        cfg.intro = self.query_one("#s_intro", Switch).value
        cfg.speichern()
        self.app.setze_farbe(cfg.farbschema, speichern=False)
        self.dismiss(True)

    def action_abbrechen(self) -> None:
        if self.erster_start:
            return  # Einrichtung muss einmal abgeschlossen werden
        self.app.setze_farbe(self.alte_farbe, speichern=False)
        self.dismiss(False)
