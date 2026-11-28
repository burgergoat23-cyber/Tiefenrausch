from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Grid, Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Static

from argus.core.i18n import t
from argus.core.kategorien import NACH_ID
from argus.core.themes import GOLD, schema
from argus.ui.screens.basis import BasisScreen, RasterMixin
from argus.ui.widgets import Kachel


class KategorieScreen(RasterMixin, BasisScreen):
    """Kachel-Raster einer Kategorie (oder ``alle`` = Gesamtkatalog)."""

    def __init__(self, kat_id: str) -> None:
        super().__init__()
        self.kat_id = kat_id
        self.TAB = kat_id if kat_id != "alle" else "home"
        self.auswahl = None

    def werkzeuge(self):
        alle = self.app.werkzeuge
        return alle if self.kat_id == "alle" else [w for w in alle if w.kategorie == self.kat_id]

    def compose(self) -> ComposeResult:
        sp = self.app.cfg.sprache
        if self.kat_id == "alle":
            titel = f"00 / {t('katalog', sp)}"
            kat = None
        else:
            kat = NACH_ID[self.kat_id]
            titel = f"{kat.id} / {kat.de.upper()}"
        liste = self.werkzeuge()
        yield from self.kopf()
        with Horizontal(id="kat-bereich"):
            with Vertical(id="kat-links"):
                with Horizontal(classes="titelzeile"):
                    yield Static(f"[b]{titel}[/]\n[dim]{t('scrollen', sp)}[/]", classes="titel farbig")
                    yield Static(f"{len(liste):02d} {t('module', sp)}", classes="zaehler")
                if kat:
                    from argus.core.erklaerungen import KATEGORIEN as ERKL

                    yield Static(ERKL.get(kat.id, ""), classes="kat-erklaerung")
                if kat and kat.hinweis:
                    yield Static(f"⚠  {kat.hinweis}", classes="hinweis")
                with VerticalScroll(id="inhalt"):
                    if not liste:
                        yield Static(t("leer", sp), classes="leer")
                    with Grid(id="raster"):
                        for w in liste:
                            k = NACH_ID[w.kategorie]
                            gesperrt = w.vip and not self.app.vip_aktiv
                            fuss = k.de.upper()
                            if w.vip:
                                fuss += " · " + t("vip_aktiv" if not gesperrt else "gesperrt", sp)
                            yield Kachel(f"{w.nr:02d}", w.name, w.beschreibung, fuss,
                                         vip=w.vip, gesperrt=gesperrt, daten=w)
            with Vertical(id="info"):
                yield Static(t("modul_fokus", sp), classes="info-kopf")
                yield Static("", id="info-text", classes="farbig")
                yield Button(t("modul_oeffnen", sp), id="oeffnen", classes="haupt")
        yield from self.fuss()

    def on_screen_resume(self) -> None:
        # VIP wurde inzwischen an-/ausgeschaltet → Seite frisch aufbauen
        if self._vip_beim_aufbau != self.app.vip_aktiv:
            self.app.switch_screen(KategorieScreen(self.kat_id))

    def on_mount(self) -> None:
        self._vip_beim_aufbau = self.app.vip_aktiv
        k = self.kacheln()
        self.query_one("#oeffnen").display = bool(k)
        if k:
            k[0].focus()

    def on_kachel_markiert(self, msg: Kachel.Markiert) -> None:
        w = msg.kachel.daten
        self.auswahl = w
        s = schema(self.app.cfg.farbschema)
        akzent = GOLD if w.vip else s.main
        stern = " ★ PREMIUM" if w.vip else ""
        netz = f"\n[dim]{t('braucht_internet', self.app.cfg.sprache)}[/]" if w.netz else ""
        from argus.core.erklaerungen import wofuer
        from rich.markup import escape

        hilfe = f"\n\n[b]{t('wofuer', self.app.cfg.sprache)}[/]\n[{s.gedimmt}]{escape(wofuer(w))}[/]"
        gesperrt = f"\n\n[bold {GOLD}]🔒 {t('vip_noetig', self.app.cfg.sprache)}[/]" if (w.vip and not self.app.vip_aktiv) else ""
        self.query_one("#info-text", Static).update(
            f"[bold {akzent}]{w.nr:02d}{stern}[/]\n\n[bold]{w.name.upper()}[/]\n\n{w.beschreibung}{hilfe}\n\n"
            f"[{akzent}]{NACH_ID[w.kategorie].de.upper()}[/]{netz}{gesperrt}"
        )
        btn = self.query_one("#oeffnen", Button)
        btn.set_class(w.vip, "vip")

    def on_kachel_geoeffnet(self, msg: Kachel.Geoeffnet) -> None:
        self.app.oeffne_werkzeug(msg.kachel.daten)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "oeffnen" and self.auswahl:
            self.app.oeffne_werkzeug(self.auswahl)
