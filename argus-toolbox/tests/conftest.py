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
