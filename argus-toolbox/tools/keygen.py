#!/usr/bin/env python3
"""Erzeugt gültige ARGUS-VIP-Schlüssel.

    python tools/keygen.py          → 1 Schlüssel
    python tools/keygen.py 5        → 5 Schlüssel
    python tools/keygen.py --pruefe ARG-XXXX-XXXX-XXXX

Beim ersten Aufruf wird keys/secret.txt mit einem zufälligen geheimen Wert
angelegt. Diese Datei NIE hochladen (steht in .gitignore). Schlüssel gelten
nur auf Rechnern mit derselben secret.txt.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from argus.core import vip  # noqa: E402


def main(args: list[str]) -> int:
    if args[:1] == ["--pruefe"] and len(args) == 2:
        ok = vip.pruefe(args[1])
        print("gültig ✔" if ok else f"ungültig ✖ – {vip.grund(args[1])}")
        return 0 if ok else 1
    anzahl = int(args[0]) if args and args[0].isdigit() else 1
    neu = not vip.secret_pfad().exists()
    pfad = vip.neues_secret()
    if neu:
        print(f"Neuer geheimer Wert angelegt: {pfad}")
    secret = vip.lade_secret()
    for _ in range(max(1, min(anzahl, 100))):
        print(vip.erzeuge(secret))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
