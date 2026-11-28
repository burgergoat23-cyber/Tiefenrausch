"""VIP-Schlüssel: ARG-XXXX-XXXX-XXXX, offline geprüft per HMAC-SHA256.

Block 1 = Zufall, Block 2+3 = Unterschrift (HMAC mit dem geheimen Wert aus
``keys/secret.txt``). HINWEIS: Das ist eine Spielerei, kein echter
Kopierschutz – wer den Code und die secret.txt hat, kann es umgehen.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import secrets
import sys
from pathlib import Path

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # ohne I, O, 0, 1 (verwechselbar)
FORMAT = re.compile(r"^ARG-([A-Z2-9]{4})-([A-Z2-9]{4})-([A-Z2-9]{4})$")


def secret_pfad() -> Path:
    """Wo die secret.txt liegt (bei der .exe: neben der .exe)."""
    if env := os.environ.get("ARGUS_SECRET_FILE"):
        return Path(env)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "keys" / "secret.txt"
    return Path(__file__).resolve().parents[2] / "keys" / "secret.txt"


def lade_secret() -> bytes | None:
    try:
        wert = secret_pfad().read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return wert.encode("utf-8") or None


def neues_secret() -> Path:
    """Legt keys/secret.txt an, falls sie fehlt. Gibt den Pfad zurück."""
    pfad = secret_pfad()
    if not pfad.exists():
        pfad.parent.mkdir(parents=True, exist_ok=True)
        pfad.write_text(secrets.token_hex(32) + "\n", encoding="utf-8")
    return pfad


def _unterschrift(secret: bytes, block: str) -> str:
    mac = hmac.new(secret, b"ARGUS-VIP:" + block.encode("ascii"), hashlib.sha256).digest()
    return "".join(ALPHABET[b % 32] for b in mac[:8])


def normalisiere(key: str) -> str:
    s = re.sub(r"[\s_]", "", (key or "").upper()).replace("–", "-")
    if re.fullmatch(r"ARG[A-Z2-9]{12}", s):
        s = f"ARG-{s[3:7]}-{s[7:11]}-{s[11:15]}"
    return s


def erzeuge(secret: bytes) -> str:
    block = "".join(secrets.choice(ALPHABET) for _ in range(4))
    sig = _unterschrift(secret, block)
    return f"ARG-{block}-{sig[:4]}-{sig[4:]}"


def pruefe(key: str, secret: bytes | None = None) -> bool:
    secret = secret if secret is not None else lade_secret()
    if not secret:
        return False
    m = FORMAT.match(normalisiere(key))
    if not m:
        return False
    return hmac.compare_digest(m.group(2) + m.group(3), _unterschrift(secret, m.group(1)))


def grund(key: str) -> str:
    """Verständliche Begründung, warum ein Schlüssel nicht geht."""
    if not FORMAT.match(normalisiere(key)):
        return "Falsches Format. So sieht ein Schlüssel aus: ARG-XXXX-XXXX-XXXX"
    if not lade_secret():
        return f"Auf diesem Rechner fehlt {secret_pfad()} – erst „python tools/keygen.py“ ausführen."
    return "Dieser Schlüssel ist ungültig."
