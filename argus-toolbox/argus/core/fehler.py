"""Technische Fehler in verständliche deutsche Sätze übersetzen."""
from __future__ import annotations

import binascii
import json
import re
import socket


def uebersetze(e: BaseException) -> str:
    name = type(e).__name__
    if isinstance(e, json.JSONDecodeError):
        return f"Kein gültiges JSON: {e.msg} (Zeile {e.lineno}, Spalte {e.colno})."
    if isinstance(e, (binascii.Error,)):
        return f"Ungültige Kodierung: {e}"
    if isinstance(e, UnicodeDecodeError):
        return "Das Ergebnis ist kein lesbarer UTF-8-Text."
    if isinstance(e, re.error):
        return f"Ungültiges Regex-Muster: {e}"
    if isinstance(e, socket.gaierror):
        return "Name nicht gefunden – Domain falsch geschrieben oder kein Internet."
    if isinstance(e, (TimeoutError, socket.timeout)):
        return "Zeitüberschreitung – das Ziel antwortet nicht."
    if isinstance(e, ConnectionRefusedError):
        return "Verbindung abgelehnt."
    if isinstance(e, (ConnectionError, OSError)) and "Network is unreachable" in str(e):
        return "Kein Internet."
    if isinstance(e, FileNotFoundError):
        return f"Datei nicht gefunden: {e.filename}"
    if isinstance(e, PermissionError):
        return "Keine Berechtigung für diese Datei/diesen Ordner."
    if isinstance(e, ValueError):
        return f"Ungültige Eingabe: {e}"
    return f"Unerwarteter Fehler ({name}): {e}"
