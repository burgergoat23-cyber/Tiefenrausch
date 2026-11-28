"""Oberfläche per Textual-Pilot (simuliertes Terminal)."""
from argus.app import ArgusApp
from argus.core.config import Config
from argus.ui.screens.home import HomeScreen
from argus.ui.screens.kategorie import KategorieScreen
from argus.ui.screens.setup import SetupScreen
from argus.ui.screens.werkzeug import WerkzeugScreen

GROESSE = (160, 45)


async def test_ersteinrichtung():
    app = ArgusApp(Config())
    async with app.run_test(size=GROESSE) as pilot:
        assert isinstance(app.screen, SetupScreen)
        await pilot.click("#s_name")
        await pilot.press(*"tester")
        await pilot.click("#s_ok")
        await pilot.pause()
        assert isinstance(app.screen, HomeScreen)
        assert Config.laden().name == "tester"


async def test_navigation_und_werkzeug():
    app = ArgusApp(Config(name="t", intro=False))
    async with app.run_test(size=GROESSE) as pilot:
        assert isinstance(app.screen, HomeScreen)
        await pilot.press("enter")  # „ARGUS betreten“
        await pilot.pause()
        assert isinstance(app.screen, KategorieScreen) and app.screen.kat_id == "01"
        await pilot.press("right", "enter")  # zweite Kachel: JSON Minify
        await pilot.pause()
        assert isinstance(app.screen, WerkzeugScreen)
        assert app.screen.klasse.name == "JSON Minify"
        app.screen.query_one("#f_json").text = '{ "a" : 1 }'
        await pilot.click("#los")
        await pilot.pause(0.3)
        assert app.screen.letztes.text == '{"a":1}'
        await pilot.press("escape")
        assert isinstance(app.screen, KategorieScreen)


async def test_tabs_und_vip_sperre():
    app = ArgusApp(Config(name="t"))
    async with app.run_test(size=GROESSE) as pilot:
        app.action_tab("07")
        await pilot.pause()
        assert isinstance(app.screen, KategorieScreen) and app.screen.kat_id == "07"
        app.action_tab("04")
        await pilot.pause()
        assert len(app.screen.kacheln()) == 14
        await pilot.press("pagedown")
        await pilot.pause()
        assert app.screen.kat_id == "05"


async def test_suche_oeffnet_werkzeug():
    app = ArgusApp(Config(name="t"))
    async with app.run_test(size=GROESSE) as pilot:
        await pilot.press("ctrl+f")
        await pilot.press(*"uuid")
        await pilot.press("enter")
        await pilot.pause(0.3)
        assert isinstance(app.screen, WerkzeugScreen) and app.screen.klasse.name == "UUID v4 Generator"


async def test_farbschema_und_animation():
    app = ArgusApp(Config(name="t"))
    async with app.run_test(size=GROESSE) as pilot:
        app.setze_farbe("gruen")
        assert app.get_css_variables()["a-main"] == "#3BE36B"
        await pilot.press("f7")
        assert app.cfg.animationen is False
        assert Config.laden().animationen is False
