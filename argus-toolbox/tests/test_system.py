"""Werkzeug-System, Einstellungen, Suche."""
import json

from conftest import ALLE

from argus.core.config import Config, config_ordner
from argus.core.kategorien import NACH_ID
from argus.core.tool import Feld, Tool, ausfuehren
from argus.ui.screens.suche import finde


def test_alle_werkzeuge_vollstaendig():
    for w in ALLE.values():
        assert w.name and w.beschreibung and w.kategorie in NACH_ID, w
        assert isinstance(w.felder, list)


def test_jedes_werkzeug_hat_einen_test():
    from pathlib import Path

    tests = "".join(p.read_text(encoding="utf-8") for p in Path(__file__).parent.glob("test_0*.py"))
    fehlend = [n for n in ALLE if f'"{n}"' not in tests]
    assert not fehlend, f"Ohne Test: {fehlend}"


def test_kein_werkzeug_stuerzt_bei_leerer_eingabe_ab():
    for w in ALLE.values():
        tool = w()
        if w.netz:
            continue
        res = ausfuehren(tool, {f.key: "" for f in tool.felder})
        assert isinstance(res.text, str)


def test_unerwarteter_fehler_wird_abgefangen():
    class Kaputt(Tool):
        felder = [Feld("x", "x")]

        def run(self, e):
            return 1 / 0

    r = ausfuehren(Kaputt(), {"x": "1"})
    assert r.warnung and "ZeroDivisionError" in r.warnung


def test_config_speichern_und_laden():
    c = Config(name="tester", farbschema="cyan")
    c.speichern()
    daten = json.loads((config_ordner() / "config.json").read_text(encoding="utf-8"))
    assert daten["name"] == "tester"
    assert Config.laden().farbschema == "cyan"


def test_config_kaputt_gibt_standard():
    config_ordner().mkdir(parents=True, exist_ok=True)
    (config_ordner() / "config.json").write_text("{kaputt", encoding="utf-8")
    assert Config.laden().name == ""


def test_suche():
    namen = [w.name for w in finde(ALLE.values(), "json")]
    assert "JSON Pretty" in namen and "YAML ↔ JSON" in namen
    assert [w.name for w in finde(ALLE.values(), "passwort stärke")] == ["Passwort-Stärke"]


def test_auge_intro_rendert_bilder():
    from argus.ui import eye_intro

    for theme in ("amber", "cyan", "green", "red"):
        eye_intro.THEME = theme
        for t in (0.0, 2.5, 6.0, 9.0, 12.5, 13.9):
            chars, col = eye_intro.render(t, 100, 30)
            assert chars.shape == (30, 100) and col.shape == (30, 100, 3)


def test_intro_ohne_terminal_kehrt_sofort_zurueck(capsys):
    from argus.ui.eye_intro import play_intro

    play_intro("amber")  # unter pytest ist stdout kein Terminal
    assert capsys.readouterr().out == ""
