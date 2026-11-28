"""Einstellungen in %APPDATA%/argus/config.json (Linux/macOS: ~/.config/argus)."""
from __future__ import annotations

import json
import os
import sys
from dataclasses import asdict, dataclass, fields
from pathlib import Path


def config_ordner() -> Path:
    if env := os.environ.get("ARGUS_HOME"):  # für Tests
        return Path(env)
    if sys.platform == "win32" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "argus"
    basis = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(basis) / "argus"


@dataclass
class Config:
    sprache: str = "de"
    name: str = ""
    farbschema: str = "amber"
    intro: bool = True
    animationen: bool = True
    vip_key: str = ""

    @property
    def eingerichtet(self) -> bool:
        return bool(self.name)

    @classmethod
    def laden(cls) -> "Config":
        pfad = config_ordner() / "config.json"
        try:
            daten = json.loads(pfad.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return cls()
        bekannt = {f.name for f in fields(cls)}
        return cls(**{k: v for k, v in daten.items() if k in bekannt})

    def speichern(self) -> None:
        ordner = config_ordner()
        ordner.mkdir(parents=True, exist_ok=True)
        tmp = ordner / "config.json.tmp"
        tmp.write_text(json.dumps(asdict(self), indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(ordner / "config.json")
