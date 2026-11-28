"""Hilfen für Datei-Werkzeuge: Pfade säubern, Ordner durchlaufen, Größen."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path

from argus.core.tool import ToolFehler

MAX_DATEIEN = 20_000
UEBERSPRINGEN = {".git", "node_modules", "__pycache__", ".venv", "venv", "$RECYCLE.BIN", "System Volume Information"}


def pfad(roh: str, *, ordner: bool = False) -> Path:
    """Pfad aus der Eingabe: Anführungszeichen weg (Windows „Als Pfad kopieren“), ~ auflösen."""
    s = (roh or "").strip().strip('"').strip("'").strip()
    if s.startswith("file://"):
        from urllib.parse import unquote, urlsplit

        s = unquote(urlsplit(s).path)
        if len(s) > 2 and s[0] == "/" and s[2] == ":":  # /C:/… → C:/…
            s = s[1:]
    if not s:
        raise ToolFehler("Bitte einen Pfad eingeben (Tipp: Datei ins Fenster ziehen fügt den Pfad ein).")
    p = Path(os.path.expandvars(os.path.expanduser(s)))
    if not p.exists():
        raise ToolFehler(f"Nicht gefunden: {p}")
    if ordner and not p.is_dir():
        raise ToolFehler(f"Das ist kein Ordner: {p}")
    if not ordner and not p.is_file():
        raise ToolFehler(f"Das ist keine Datei: {p}")
    return p


def anzeige(p: Path) -> str:
    """Pfad kurz anzeigen: Benutzerordner als ~ (z. B. ~/Bilder statt C:\\Users\\Max\\Bilder)."""
    try:
        return "~" + os.sep + str(Path(p).resolve().relative_to(Path.home().resolve()))
    except (ValueError, OSError):
        return str(p)


def groesse(n: float) -> str:
    for einheit in ("Bytes", "KB", "MB", "GB", "TB"):
        if n < 1024 or einheit == "TB":
            return f"{n:.0f} {einheit}" if einheit == "Bytes" else f"{n:.1f} {einheit}".replace(".", ",")
        n /= 1024
    return str(n)


def dateien_in(ordner: Path, *, rekursiv: bool = True, endungen: set[str] | None = None):
    """Alle Dateien (höchstens MAX_DATEIEN), versteckte Systemordner werden übersprungen."""
    anzahl = 0
    for wurzel, unterordner, namen in os.walk(ordner):
        unterordner[:] = sorted(u for u in unterordner if u not in UEBERSPRINGEN)
        for name in sorted(namen):
            p = Path(wurzel) / name
            if endungen and p.suffix.lower() not in endungen:
                continue
            if p.is_symlink() or not p.is_file():
                continue
            anzahl += 1
            if anzahl > MAX_DATEIEN:
                return
            yield p
        if not rekursiv:
            return


def hash_datei(p: Path, algo: str = "sha256") -> str:
    h = hashlib.new(algo)
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()
