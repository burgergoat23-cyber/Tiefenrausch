"""ARGUS – Hauptprogramm."""
from __future__ import annotations

import subprocess
import sys

from textual.app import App
from textual.binding import Binding

from argus.core.config import Config
from argus.core.i18n import t
from argus.core.kategorien import NACH_ID
from argus.core.themes import GOLD, GOLD_DUNKEL, schema
from argus.core.tool import Tool, lade_alle

CSS = """
Screen { background: $a-grund; color: $a-text; }
* { scrollbar-color: $a-dunkel; scrollbar-color-hover: $a-main; scrollbar-color-active: $a-hell;
    scrollbar-background: $a-grund; scrollbar-background-hover: $a-grund; scrollbar-background-active: $a-grund;
    link-style: none; link-style-hover: bold; link-background-hover: $a-flaeche; }
Switch { background: $a-grund; border: tall $a-dunkel; }
Switch > .switch--slider { color: $a-dunkel; background: #141414; }
Switch.-on > .switch--slider { color: $a-main; }
Switch:focus { border: tall $a-main; }
#kopf { height: auto; padding: 1 2 0 2; }
#kopf-oben { height: 4; }
#vip-badge { width: 16; height: 3; border: round $a-gold-dunkel; content-align: center middle; text-style: bold; }
#logo { width: 1fr; height: 4; content-align: center middle; }
#profil-box { width: 22; height: 4; border: round $a-dunkel; padding: 0 1; }
#leiste { height: 1; margin-top: 1; }
#mini-kopf { display: none; height: 1; }
.flach #kopf { padding: 0 2; }
.flach #kopf-oben, .flach #leiste { display: none; }
.flach #mini-kopf { display: block; }
.flach .titelzeile { padding-top: 0; }
.schmal #vip-badge, .schmal #profil-box { display: none; }
.schmal #info { display: none; }
.schmal #inhalt, .schmal #werkzeug { padding: 0 1; }
#tabs { height: 3; border-top: solid $a-dunkel; border-bottom: solid $a-dunkel; padding: 0 2; overflow-x: auto; }
#fuss { dock: bottom; height: 1; background: $a-flaeche; }

.titelzeile { height: 3; padding: 1 2 0 2; }
.titel { width: 1fr; }
.zaehler { width: auto; color: $a-main; text-style: bold; }
.hinweis { margin: 1 2 0 2; color: $a-gold; text-style: bold; }
.kat-erklaerung { margin: 1 2 0 2; color: $a-gedimmt; }
#wofuer { margin-top: 1; padding: 0 2; border-left: thick $a-main; background: $a-flaeche; }
.flach .kat-erklaerung { display: none; }
.leer { margin: 1 2; color: $a-gedimmt; }
#inhalt { padding: 1 2; }
#raster { grid-size: 3; grid-gutter: 1 2; grid-rows: 5; height: auto; }
Kachel { height: 5; border: round $a-dunkel; background: $a-grund; padding: 0 1; }
Kachel:hover { border: round $a-main; }
Kachel:focus { border: heavy $a-main; background: $a-flaeche; }
Kachel.vip { border: round $a-gold-dunkel; }
Kachel.vip:focus { border: heavy $a-gold; }
Kachel.gesperrt { border: round #3a3a3a; }
Kachel.gesperrt:focus { border: heavy #777777; }

#kat-bereich { height: 1fr; }
#kat-links { width: 1fr; }
#info { width: 32; border-left: solid $a-dunkel; padding: 1 2; }
.info-kopf { color: $a-gedimmt; margin-bottom: 1; }
#info-text { height: auto; margin-bottom: 1; }

Button { background: $a-flaeche; color: $a-text; border: tall $a-dunkel; min-width: 12; margin: 0 1 0 0; }
Button:hover { background: $a-dunkel; }
Button:focus { border: tall $a-main; text-style: bold; }
Button.haupt { background: $a-main; color: $a-grund; border: tall $a-hell; text-style: bold; }
Button.haupt:focus { border: tall $a-text; }
Button.vip { background: $a-gold-dunkel; color: $a-gold; border: tall $a-gold; }
#betreten { margin-top: 2; width: 32; }

#werkzeug { padding: 1 2; }
.hilfe { color: $a-gedimmt; margin: 1 0 0 0; }
#formular { height: auto; margin-top: 1; }
.feld-label { color: $a-main; margin-top: 1; text-style: bold; }
Input, TextArea, Select > SelectCurrent { background: #141414; border: tall $a-dunkel; }
Input:focus, TextArea:focus, Select:focus > SelectCurrent { border: tall $a-main; }
TextArea.mehrzeilig { height: 8; }
.knoepfe { height: auto; margin-top: 1; }
#ergebnis { margin-top: 1; padding: 1 2; border: round $a-dunkel; background: $a-flaeche; height: auto; min-height: 3; }
#ergebnis.fehler { border: round red; }

SetupScreen, SucheScreen { align: center middle; background: $a-grund 70%; }
#setup-box { width: 64; height: auto; max-height: 90%; border: round $a-main; background: $a-flaeche; padding: 1 3; }
.setup-titel { color: $a-main; margin-bottom: 1; }
#setup-felder { height: auto; max-height: 24; }
#setup-felder Label { margin-top: 1; text-style: bold; }
#s_ok { width: 100%; margin-top: 1; }
#such-box { width: 90; height: 30; border: round $a-main; background: $a-flaeche; padding: 1 2; }
#such-liste { height: 1fr; background: $a-grund; margin-top: 1; }
#text-inhalt { margin-top: 1; }
#vip-box { height: auto; margin-top: 1; max-width: 80; }
#vip-key { margin: 1 0; }
#vip-meldung { margin-top: 1; height: auto; }
VipIntro { background: #07060a; }
#vip-bild { width: 100%; height: 100%; }
"""


class ArgusApp(App):
    TITLE = "ARGUS"
    CSS = CSS
    BINDINGS = [
        Binding("ctrl+c", "quit", "Beenden", priority=True),
        Binding("ctrl+q", "quit", show=False, priority=True),
        Binding("ctrl+f", "suche", "Suche", priority=True),
        Binding("f4", "aussehen", "Aussehen"),
        Binding("f7", "animationen", "Animationen"),
    ]

    def __init__(self, cfg: Config | None = None) -> None:
        self.cfg = cfg or Config.laden()
        self._vip_cache: tuple[str, bool] | None = None
        super().__init__()
        self.werkzeuge: list[type[Tool]] = lade_alle()

    # ---- Farben ------------------------------------------------------
    def get_css_variables(self) -> dict[str, str]:
        v = super().get_css_variables()
        s = schema(self.cfg.farbschema)
        v.update({
            "a-main": s.main, "a-hell": s.hell, "a-dunkel": s.dunkel, "a-flaeche": s.flaeche,
            "a-grund": s.grund, "a-text": s.text, "a-gedimmt": s.gedimmt,
            "a-gold": GOLD, "a-gold-dunkel": GOLD_DUNKEL,
        })
        return v

    def setze_farbe(self, key: str, speichern: bool = True) -> None:
        self.cfg.farbschema = key
        if speichern:
            self.cfg.speichern()
        self.refresh_css()
        for scr in self.screen_stack:
            if hasattr(scr, "neu_zeichnen"):
                scr.neu_zeichnen()

    @property
    def vip_aktiv(self) -> bool:
        if self._vip_cache is None or self._vip_cache[0] != self.cfg.vip_key:
            from argus.core import vip

            self._vip_cache = (self.cfg.vip_key, bool(self.cfg.vip_key) and vip.pruefe(self.cfg.vip_key))
        return self._vip_cache[1]

    def setze_vip(self, key: str) -> None:
        self.cfg.vip_key = key
        self.cfg.speichern()
        self._vip_cache = None

    # ---- Start -------------------------------------------------------
    def on_mount(self) -> None:
        from argus.ui.screens.home import HomeScreen
        from argus.ui.screens.setup import SetupScreen

        self.push_screen(HomeScreen())
        if not self.cfg.eingerichtet:
            self.push_screen(SetupScreen(erster_start=True), callback=lambda _: self.alles_neu())
        self.animation_level = "basic" if self.cfg.animationen else "none"

    def alles_neu(self) -> None:
        """Nach Sprach-/Namensänderung die Seiten neu aufbauen."""
        from argus.ui.screens.home import HomeScreen

        while len(self.screen_stack) > 1:
            self.pop_screen()
        self.push_screen(HomeScreen())

    # ---- Navigation --------------------------------------------------
    def action_tab(self, key: str) -> None:
        from argus.ui.screens.home import HomeScreen
        from argus.ui.screens.kategorie import KategorieScreen

        while len(self.screen_stack) > 2:
            self.pop_screen()
        if key == "home":
            if not isinstance(self.screen, HomeScreen):
                self.switch_screen(HomeScreen())
            return
        self.switch_screen(KategorieScreen(key))

    def action_katalog(self) -> None:
        from argus.ui.screens.kategorie import KategorieScreen

        self.push_screen(KategorieScreen("alle"))

    def action_suche(self) -> None:
        from argus.ui.screens.suche import SucheScreen

        if not isinstance(self.screen, SucheScreen):
            self.push_screen(SucheScreen())

    def action_aussehen(self) -> None:
        from argus.ui.screens.setup import SetupScreen

        if isinstance(self.screen, SetupScreen):
            return
        alt_sp = self.cfg.sprache

        def fertig(ok: bool | None) -> None:
            if ok and self.cfg.sprache != alt_sp:
                self.alles_neu()
            else:
                for scr in self.screen_stack:
                    if hasattr(scr, "neu_zeichnen"):
                        scr.neu_zeichnen()

        self.push_screen(SetupScreen(), callback=fertig)

    def action_neuigkeiten(self) -> None:
        from argus.ui.screens.info import NeuigkeitenScreen

        self.push_screen(NeuigkeitenScreen())

    def action_ueber(self) -> None:
        from argus.ui.screens.info import UeberScreen

        self.push_screen(UeberScreen())

    def action_vip(self) -> None:
        from argus.ui.screens.vip import VipScreen

        if not isinstance(self.screen, VipScreen):
            self.push_screen(VipScreen())

    def action_animationen(self) -> None:
        self.cfg.animationen = not self.cfg.animationen
        self.cfg.speichern()
        self.animation_level = "basic" if self.cfg.animationen else "none"
        self.notify(f"{t('animationen', self.cfg.sprache)} {t('an' if self.cfg.animationen else 'aus', self.cfg.sprache)}", timeout=2)
        for w in self.screen.query("Fuss"):
            w.refresh()

    def oeffne_werkzeug(self, klasse: type[Tool]) -> None:
        from argus.ui.screens.werkzeug import WerkzeugScreen

        if klasse.vip and not self.vip_aktiv:
            self.notify(f"🔒 {t('vip_noetig', self.cfg.sprache)} – {t('vip_tipp', self.cfg.sprache)}",
                        title=NACH_ID[klasse.kategorie].de, severity="warning", timeout=4)
            return
        self.push_screen(WerkzeugScreen(klasse))

    # ---- Zwischenablage ---------------------------------------------
    def kopiere(self, text: str) -> None:
        self.copy_to_clipboard(text)  # OSC 52 (Windows Terminal kann das)
        if sys.platform == "win32":
            try:
                subprocess.run(["clip"], input=text.encode("utf-16-le"), check=False,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except OSError:
                pass
        self.notify(t("kopiert", self.cfg.sprache), timeout=2)


def selbsttest() -> int:
    """Kurzer Funktionstest ohne Oberfläche (z. B. für die fertige .exe)."""
    from argus import VERSION
    from argus.core.tool import ausfuehren

    werkzeuge = lade_alle()
    print(f"ARGUS {VERSION} – {len(werkzeuge)} Werkzeuge geladen")
    proben = {"JsonPretty": {"json": '{"ok":true}', "einzug": "2"}, "HashText": {"text": "abc"},
              "SubnetCalc": {"netz": "192.168.1.0/24"}, "SnowflakeDecode": {"id": "175928847299117063"},
              "PhoneRecon": {"nummer": "+49 30 1234567", "land": "DE"}}
    fehler = 0
    for w in werkzeuge:
        if w.__name__ in proben:
            res = ausfuehren(w(), proben[w.__name__])
            ok = res.warnung is None
            fehler += not ok
            print(f"  {'OK ' if ok else 'FEHLER'} {w.name}: {res.text.splitlines()[0][:60]}")
    try:
        import PIL, pypdf, charset_normalizer, zxingcpp, dns.resolver, httpx, yaml, numpy  # noqa: F401
        print("  OK  alle Bibliotheken vorhanden")
    except ImportError as err:
        fehler += 1
        print(f"  FEHLER Bibliothek fehlt: {err.name}")
    print("Selbsttest bestanden ✔" if not fehler else f"Selbsttest: {fehler} Fehler ✖")
    return 1 if fehler else 0


def absturz_melden(err: BaseException) -> None:
    """Statt Fehler-Kauderwelsch: kurze deutsche Meldung + Protokoll-Datei."""
    import traceback

    from argus.core.config import config_ordner

    try:
        ordner = config_ordner()
        ordner.mkdir(parents=True, exist_ok=True)
        log = ordner / "absturz.log"
        log.write_text("".join(traceback.format_exception(err)), encoding="utf-8")
        wo = f"Details stehen in: {log}"
    except OSError:
        wo = ""
    print("\nARGUS ist leider abgestürzt. Bitte neu starten.")
    if wo:
        print(wo + "\n(Diese Datei kannst du zum Melden des Fehlers schicken.)")


def main() -> None:
    if "--version" in sys.argv:
        from argus import VERSION

        print(f"ARGUS {VERSION}")
        return
    if "--selbsttest" in sys.argv:
        raise SystemExit(selbsttest())
    cfg = Config.laden()
    if cfg.intro and "--kein-intro" not in sys.argv:
        try:
            from argus.core.themes import INTRO_THEME
            from argus.ui.eye_intro import play_intro

            play_intro(INTRO_THEME.get(cfg.farbschema, "amber"))
        except Exception:  # Intro darf den Start nie verhindern
            pass
    app = ArgusApp(cfg)
    try:
        app.run()
    except KeyboardInterrupt:
        pass
    except Exception as err:  # noqa: BLE001
        absturz_melden(err)
        if sys.platform == "win32":
            input("Enter drücken zum Schließen …")
        return
    # Abschied: aus der Pupille heraus, das Auge schließt sich
    if app.cfg.intro and "--kein-intro" not in sys.argv:
        try:
            from argus.core.themes import INTRO_THEME
            from argus.ui.eye_intro import play_outro

            play_outro(INTRO_THEME.get(app.cfg.farbschema, "amber"))
        except Exception:
            pass


if __name__ == "__main__":
    main()
