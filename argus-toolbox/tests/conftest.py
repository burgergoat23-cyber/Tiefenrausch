import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from argus.core.tool import Ergebnis, ausfuehren, lade_alle  # noqa: E402

ALLE = {w.__name__: w for w in lade_alle()}


def lauf(klasse: str, **eingaben) -> Ergebnis:
    tool = ALLE[klasse]()
    standard = {f.key: f.standard for f in tool.felder}
    standard.update(eingaben)
    return ausfuehren(tool, standard)


@pytest.fixture(autouse=True)
def eigener_config_ordner(tmp_path, monkeypatch):
    monkeypatch.setenv("ARGUS_HOME", str(tmp_path / "argus"))


# ---------------------------------------------------------------- Netz-Attrappen
@pytest.fixture
def fake_dns(monkeypatch):
    """Feste DNS-Antworten: dict {(name, typ): [einträge]}; fehlender Name → NXDOMAIN."""
    from argus.core import netz
    from argus.core.tool import ToolFehler

    daten: dict = {}

    def abfrage(name, typ):
        if not any(n == name for n, _ in daten):
            raise ToolFehler(f"Domain „{name}“ nicht gefunden.")
        return daten.get((name, typ), [])

    monkeypatch.setattr(netz, "dns_abfrage", abfrage)
    return daten


@pytest.fixture
def fake_http(monkeypatch):
    """Feste HTTP-Antworten: dict {url-anfang: (status, json_oder_text)}."""
    import httpx

    from argus.core import netz

    antworten: dict = {}
    anfragen: list = []

    def handler(request: httpx.Request):
        anfragen.append(request)
        url = str(request.url)
        for anfang, wert in antworten.items():
            if anfang == "_anfragen" or not url.startswith(anfang):
                continue
            status, inhalt, *rest = wert
            kopf = rest[0] if rest else {}
            if isinstance(inhalt, Exception):
                raise inhalt
            if isinstance(inhalt, (dict, list)):
                return httpx.Response(status, json=inhalt, headers=kopf)
            return httpx.Response(status, text=inhalt, headers=kopf)
        raise httpx.ConnectError("Name or service not known")

    monkeypatch.setattr(netz, "TRANSPORT", httpx.MockTransport(handler))
    antworten["_anfragen"] = (0, anfragen)  # Zugriff für Tests
    return antworten


@pytest.fixture
def fake_befehl(monkeypatch):
    from argus.core import netz

    aufrufe = []
    ausgabe = {"text": ""}

    def befehl(args, timeout=60):
        aufrufe.append(args)
        return ausgabe["text"]

    monkeypatch.setattr(netz, "befehl", befehl)
    ausgabe["aufrufe"] = aufrufe
    return ausgabe
