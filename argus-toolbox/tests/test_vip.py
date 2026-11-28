import subprocess
import sys
from pathlib import Path

import pytest

from argus.core import vip

SECRET = b"test-geheimnis"


@pytest.fixture
def secret_datei(tmp_path, monkeypatch):
    pfad = tmp_path / "keys" / "secret.txt"
    monkeypatch.setenv("ARGUS_SECRET_FILE", str(pfad))
    return pfad


def test_key_format_und_pruefung():
    for _ in range(50):
        k = vip.erzeuge(SECRET)
        assert vip.FORMAT.match(k), k
        assert vip.pruefe(k, SECRET)
        assert not vip.pruefe(k, b"anderes-geheimnis")


def test_key_normalisieren():
    k = vip.erzeuge(SECRET)
    assert vip.pruefe(k.lower(), SECRET)
    assert vip.pruefe(" " + k.replace("-", "") + " ", SECRET)


def test_gefaelschte_keys():
    k = vip.erzeuge(SECRET)
    kaputt = k[:-1] + ("A" if k[-1] != "A" else "B")
    assert not vip.pruefe(kaputt, SECRET)
    assert not vip.pruefe("ARG-AAAA-AAAA-AAAA", SECRET)
    assert not vip.pruefe("quatsch", SECRET)
    assert not vip.pruefe(k, None) or vip.lade_secret()  # ohne secret.txt nie gültig


def test_keygen_skript(secret_datei):
    skript = Path(__file__).resolve().parents[1] / "tools" / "keygen.py"
    env = {"ARGUS_SECRET_FILE": str(secret_datei), "PATH": "/usr/bin:/bin", "PYTHONIOENCODING": "utf-8"}
    aus = subprocess.run([sys.executable, str(skript), "3"], capture_output=True, text=True, env=env, check=True).stdout
    assert secret_datei.exists() and "Neuer geheimer Wert" in aus
    keys = [z for z in aus.splitlines() if z.startswith("ARG-")]
    assert len(keys) == 3 and all(vip.pruefe(k) for k in keys)
    ok = subprocess.run([sys.executable, str(skript), "--pruefe", keys[0]], capture_output=True, text=True, env=env)
    assert ok.returncode == 0
    nein = subprocess.run([sys.executable, str(skript), "--pruefe", "ARG-AAAA-AAAA-AAAA"], capture_output=True, text=True, env=env)
    assert nein.returncode == 1


def test_grund_meldungen(secret_datei):
    assert "Format" in vip.grund("abc")
    assert "fehlt" in vip.grund("ARG-AAAA-AAAA-AAAA")
    vip.neues_secret()
    assert vip.grund("ARG-AAAA-AAAA-AAAA") == "Dieser Schlüssel ist ungültig."


async def test_vip_freischalten_in_der_app(secret_datei):
    from argus.app import ArgusApp
    from argus.core.config import Config
    from argus.ui.screens.kategorie import KategorieScreen
    from argus.ui.screens.vip import VipIntro, VipScreen
    from argus.ui.screens.werkzeug import WerkzeugScreen

    vip.neues_secret()
    key = vip.erzeuge(vip.lade_secret())
    app = ArgusApp(Config(name="t"))
    async with app.run_test(size=(160, 45)) as pilot:
        app.action_tab("02")
        await pilot.pause()
        assert app.vip_aktiv is False
        app.action_vip()
        await pilot.pause()
        assert isinstance(app.screen, VipScreen)
        await pilot.press(*"ARG-AAAA-AAAA-AAAA", "enter")
        await pilot.pause()
        assert "ungültig" in str(app.screen.query_one("#vip-meldung").render())
        app.screen.query_one("#vip-key").value = key.lower()
        await pilot.press("enter")
        await pilot.pause()
        assert app.vip_aktiv and Config.laden().vip_key == key
        assert isinstance(app.screen, VipIntro)
        await pilot.pause(0.3)
        await pilot.press("enter")  # Intro überspringen
        await pilot.press("escape")  # zurück zur Kategorie
        await pilot.pause()
        assert isinstance(app.screen, KategorieScreen)
        # Schlüssel entfernen sperrt wieder
        app.setze_vip("")
        assert app.vip_aktiv is False


async def test_gesperrtes_werkzeug_oeffnet_nicht():
    from argus.app import ArgusApp
    from argus.core.config import Config
    from argus.core.tool import Tool
    from argus.ui.screens.werkzeug import WerkzeugScreen

    class Geheim(Tool):
        vip = True
        kategorie = "05"

        def run(self, e):
            return "x"

    app = ArgusApp(Config(name="t"))
    async with app.run_test(size=(160, 45)) as pilot:
        app.oeffne_werkzeug(Geheim)
        await pilot.pause()
        assert not isinstance(app.screen, WerkzeugScreen)
