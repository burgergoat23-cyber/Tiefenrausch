#!/usr/bin/env python3
"""Schreibt argus/modules/_liste.py neu (nach dem Anlegen neuer Werkzeug-Dateien)."""
import pkgutil
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(WURZEL))

import argus.modules as pkg  # noqa: E402


def namen() -> list[str]:
    return sorted(i.name for i in pkgutil.walk_packages(pkg.__path__, pkg.__name__ + ".")
                  if not i.ispkg and not i.name.endswith("._liste"))


if __name__ == "__main__":
    n = namen()
    (WURZEL / "argus" / "modules" / "_liste.py").write_text(
        '"""Alle Werkzeug-Module (für die .exe – PyInstaller findet sie sonst nicht immer).\n\n'
        'Wird von tests/test_system.py geprüft. Neu erzeugen:  python tools/modulliste.py\n"""\n'
        "MODULE = [\n" + "".join(f'    "{x}",\n' for x in n) + "]\n", encoding="utf-8")
    print(f"{len(n)} Module eingetragen.")
