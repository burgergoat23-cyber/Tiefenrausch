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


def test_jedes_werkzeug_hat_eine_erklaerung():
    from argus.core.erklaerungen import KATEGORIEN, WOFUER

    fehlend = [n for n in ALLE if n not in WOFUER]
    assert not fehlend, f"Ohne Erklärung: {fehlend}"
    assert set(KATEGORIEN) == set(NACH_ID)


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


def test_modulliste_ist_aktuell():
    """argus/modules/_liste.py muss alle Werkzeug-Dateien enthalten (wichtig für die .exe)."""
    import importlib.util
    import sys
    from pathlib import Path

    pfad = Path(__file__).resolve().parents[1] / "tools" / "modulliste.py"
    spec = importlib.util.spec_from_file_location("modulliste", pfad)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    from argus.modules._liste import MODULE

    assert MODULE == mod.namen(), "Bitte  python tools/modulliste.py  ausführen"


def test_selbsttest(capsys):
    from argus.app import selbsttest

    assert selbsttest() == 0
    aus = capsys.readouterr().out
    assert "82 Werkzeuge" in aus and "bestanden" in aus


def test_absturz_wird_protokolliert(capsys):
    from argus.app import absturz_melden
    from argus.core.config import config_ordner

    try:
        raise RuntimeError("Testfehler")
    except RuntimeError as err:
        absturz_melden(err)
    assert "abgestürzt" in capsys.readouterr().out
    assert "Testfehler" in (config_ordner() / "absturz.log").read_text(encoding="utf-8")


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


def test_auge_abschied():
    """Abschied: erst Weltraum, dann ein offenes Auge, am Ende geschlossen und dunkel."""
    from argus.ui import eye_intro as ei

    W, H = 100, 30

    def iris_zellen(u):
        chars, col = ei.render_outro(u, W, H)
        hell = col.sum(axis=2)
        orange = (col[..., 0] > 0.45) & (col[..., 2] < 0.25) & (chars != 32)
        return int(orange.sum()), float(hell.mean())

    offen, _ = iris_zellen(2.9)          # Auge offen, schaut in die Kamera
    zu, _ = iris_zellen(3.85)            # Lider geschlossen
    _, dunkel = iris_zellen(ei.OUTRO_DAUER)
    assert offen > 3 * max(zu, 1), (offen, zu)
    assert dunkel < 0.01
    t0, s0, a0 = ei.outro_zustand(0.0)
    assert t0 > 7 and s0 == 0 and a0 == 0  # startet tief in der Pupille


def test_abschied_ohne_terminal(capsys):
    from argus.ui.eye_intro import play_outro

    play_outro("amber")
    assert capsys.readouterr().out == ""
