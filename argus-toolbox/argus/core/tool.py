"""Werkzeug-System.

Jedes Werkzeug ist eine Klasse mit ``name``, ``beschreibung``, ``kategorie``,
``vip`` und ``run(eingaben) -> ergebnis``. Sobald eine Unterklasse einen
``name`` hat, meldet sie sich selbst an (siehe ``REGISTRY``).

Neues Werkzeug:  Datei in ``argus/modules/<kategorie>/`` anlegen, Klasse von
``Tool`` ableiten, ``felder`` und ``run`` ausfüllen – fertig.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar


class ToolFehler(Exception):
    """Verständliche Fehlermeldung für den Nutzer (wird rot angezeigt)."""


@dataclass
class Feld:
    """Ein Eingabefeld eines Werkzeugs."""

    key: str
    label: str
    art: str = "text"  # text | mehrzeilig | auswahl | zahl | schalter | datei | ordner
    optionen: list[str] = field(default_factory=list)
    standard: Any = ""
    hinweis: str = ""
    pflicht: bool = True


@dataclass
class Ergebnis:
    """Ergebnis eines Werkzeugs.

    ``text``   – reiner Text (wird kopiert)
    ``markup`` – optional schön formatierte Fassung (Rich-Markup) für die Anzeige
    """

    text: str
    markup: str | None = None
    warnung: str | None = None


@dataclass
class Aktion:
    """Zusätzlicher Knopf in der Werkzeug-Ansicht (z. B. "Kopie speichern")."""

    key: str
    label: str


REGISTRY: list[type["Tool"]] = []


class Tool:
    name: ClassVar[str] = ""
    beschreibung: ClassVar[str] = ""
    kategorie: ClassVar[str] = ""  # "01" … "09"
    nr: ClassVar[int] = 99  # Reihenfolge innerhalb der Kategorie
    vip: ClassVar[bool] = False
    netz: ClassVar[bool] = False  # braucht Internet
    felder: ClassVar[list[Feld]] = []
    aktionen: ClassVar[list[Aktion]] = []
    hilfe: ClassVar[str] = ""  # längerer Text für die Info-Spalte

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        if cls.name:
            REGISTRY.append(cls)

    def run(self, eingaben: dict[str, Any]) -> Ergebnis | str:  # pragma: no cover
        raise NotImplementedError

    def aktion(self, key: str, eingaben: dict[str, Any]) -> Ergebnis | str:  # pragma: no cover
        raise ToolFehler("Unbekannte Aktion")

    # ---- Hilfen für Werkzeuge ---------------------------------------
    @staticmethod
    def text(eingaben: dict, key: str, pflicht: bool = True) -> str:
        wert = eingaben.get(key, "")
        wert = "" if wert is None else str(wert)
        if pflicht and not wert.strip():
            raise ToolFehler("Bitte zuerst etwas eingeben.")
        return wert


def ausfuehren(tool: Tool, eingaben: dict[str, Any], aktion: str | None = None) -> Ergebnis:
    """Führt ein Werkzeug sicher aus – stürzt nie ab."""
    try:
        res = tool.aktion(aktion, eingaben) if aktion else tool.run(eingaben)
    except ToolFehler as e:
        return Ergebnis(text=str(e), warnung=str(e))
    except Exception as e:  # noqa: BLE001 – absichtlich alles abfangen
        from argus.core.fehler import uebersetze

        msg = uebersetze(e)
        return Ergebnis(text=msg, warnung=msg)
    if isinstance(res, str):
        res = Ergebnis(text=res)
    return res


def lade_alle() -> list[type[Tool]]:
    """Importiert alle Werkzeug-Module und gibt die Liste sortiert zurück."""
    import importlib
    import pkgutil

    import argus.modules as pkg
    from argus.modules._liste import MODULE

    for name in MODULE:  # feste Liste – funktioniert auch in der .exe
        importlib.import_module(name)
    try:  # zusätzlich alles, was im Ordner liegt (neue Werkzeuge ohne Listeneintrag)
        for info in pkgutil.walk_packages(pkg.__path__, pkg.__name__ + "."):
            importlib.import_module(info.name)
    except Exception:
        pass
    return sorted(REGISTRY, key=lambda t: (t.kategorie, t.nr, t.name))
