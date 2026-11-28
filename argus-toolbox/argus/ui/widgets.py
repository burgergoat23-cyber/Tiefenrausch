"""Gemeinsame Bausteine: Kopf, Tabs, Fußleiste, Kacheln."""
from __future__ import annotations

import time

from rich.markup import escape
from rich.text import Text
from textual.app import ComposeResult
from textual.containers import Horizontal, Vertical
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Static

from argus.core.i18n import t
from argus.core.kategorien import KATEGORIEN
from argus.core.themes import GOLD, schema
from argus.ui.logo import logo


def app_cfg(widget: Widget):
    return widget.app.cfg  # type: ignore[attr-defined]


class Logo(Static):
    """Pixel-Logo; ein Glanz-Streifen wandert, wenn Animationen an sind."""

    def on_mount(self) -> None:
        self._start = time.monotonic()
        self.set_interval(1 / 12, self.refresh)

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        glanz = None
        if cfg.animationen:
            p = ((time.monotonic() - self._start) % 6.0) / 6.0
            glanz = p * 1.6 - 0.3
        return logo(s.hell, s.main, glanz)


class Leiste(Static):
    """Trennlinie unter dem Logo mit wanderndem Abschnitt."""

    def on_mount(self) -> None:
        self._start = time.monotonic()
        self.set_interval(1 / 10, self.refresh)

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        w = max(10, self.size.width)
        seg = max(6, w // 6)
        if cfg.animationen:
            pos = int(((time.monotonic() - self._start) * 14) % (w + seg)) - seg
        else:
            pos = 0
        out = Text(no_wrap=True)
        for x in range(w):
            if pos <= x < pos + seg:
                out.append("━", style=s.main)
            else:
                out.append("─", style=s.dunkel)
        return out


class VipBadge(Static):
    def render(self) -> Text:
        cfg = app_cfg(self)
        if self.app.vip_aktiv:  # type: ignore[attr-defined]
            return Text.from_markup(f"[bold {GOLD}]◆ VIP ON ◆[/]")
        return Text.from_markup(f"[bold {GOLD}]VIP ZONE[/]")

    def on_click(self) -> None:
        self.app.action_vip()  # type: ignore[attr-defined]


class ProfilBox(Static):
    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        sp = cfg.sprache
        name = (cfg.name or t("gast", sp))[:12]
        return Text.from_markup(f"[bold {s.text}]{escape(name)}[/]  [{s.main}]{t('profil_kurz', sp)}[/]\n[{s.gedimmt}]{t('f4_aussehen', sp)}[/]")

    def on_click(self) -> None:
        self.app.action_aussehen()  # type: ignore[attr-defined]


class MiniKopf(Static):
    """Einzeilige Kopfzeile für niedrige Fenster (statt großem Logo)."""

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        vip = f"[bold {GOLD}]◆ VIP ON[/]" if self.app.vip_aktiv else f"[{s.gedimmt}]VIP ZONE[/]"  # type: ignore[attr-defined]
        name = escape((cfg.name or t("gast", cfg.sprache))[:16])
        return Text.from_markup(f"[bold {s.hell}]▌ A R G U S ▐[/]   {vip}   [{s.gedimmt}]·[/]   [{s.text}]{name}[/]")

    def on_click(self, event) -> None:
        if 16 <= event.x <= 28:
            self.app.action_vip()  # type: ignore[attr-defined]
        elif event.x > 30:
            self.app.action_aussehen()  # type: ignore[attr-defined]


class Kopf(Vertical):
    def compose(self) -> ComposeResult:
        yield MiniKopf(id="mini-kopf")
        with Horizontal(id="kopf-oben"):
            yield VipBadge(id="vip-badge")
            yield Logo(id="logo")
            yield ProfilBox(id="profil-box")
        yield Leiste(id="leiste")


class Tabs(Static):
    """Kategorie-Tabs. Klick, Bild↑/Bild↓ oder Zifferntaste wechselt."""

    def __init__(self, aktiv: str = "home", **kw) -> None:
        super().__init__(**kw)
        self.aktiv = aktiv
        self._bereiche: list[tuple[int, int, str]] = []

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        vip = self.app.vip_aktiv  # type: ignore[attr-defined]

        def labels(stufe: int) -> list[str]:
            out = []
            for k in KATEGORIEN:
                if stufe == 0 or k.id == self.aktiv:
                    label = f"{k.id} {k.de.upper()}"
                elif stufe == 1:
                    label = f"{k.id} {k.de.split()[0].upper()}"
                else:
                    label = k.id
                if k.vip and not vip and (stufe == 0 or k.id == self.aktiv):
                    label += " 🔒"
                out.append(label)
            return out

        breite = self.content_size.width or 160
        for stufe in (0, 1, 2):
            namen = labels(stufe)
            if sum(Text(n).cell_len + 3 for n in namen) + 14 <= breite:
                break
        eintraege = [("home", "‹ HOME", s.main)]
        for k, label in zip(KATEGORIEN, namen):
            farbe = GOLD if k.vip else s.main
            if k.vip and not vip:
                farbe = GOLD if k.id == self.aktiv else s.gedimmt
            eintraege.append((k.id, label, farbe))
        eintraege.append(("suche", "⌕", s.main))

        out = Text(no_wrap=True)
        self._bereiche = []
        for key, label, farbe in eintraege:
            start = out.cell_len
            if key == self.aktiv:
                out.append(f" {label} ", style=f"bold {s.grund} on {farbe}")
            else:
                out.append(f" {label} ", style=farbe)
            self._bereiche.append((start, out.cell_len, key))
            out.append(" ")
        return out

    def on_click(self, event) -> None:
        for start, ende, key in self._bereiche:
            if start <= event.x < ende:
                if key == "suche":
                    self.app.action_suche()  # type: ignore[attr-defined]
                else:
                    self.app.action_tab(key)  # type: ignore[attr-defined]
                return


class Fuss(Static):
    def on_mount(self) -> None:
        self.set_interval(1, self.refresh)

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        sp = cfg.sprache
        strg = "STRG" if sp == "de" else "CTRL"
        an = t("an" if cfg.animationen else "aus", sp)
        vip = f"[bold {GOLD}]◆ VIP ON[/]" if self.app.vip_aktiv else f"[{s.gedimmt}]{t('vip_aus', sp)}[/]"  # type: ignore[attr-defined]
        uhr = f"[{s.text}]{time.strftime('%H:%M:%S')}[/]"
        trenner = f"  [{s.gedimmt}]/[/]  "
        varianten = [  # von ausführlich bis ganz knapp – die erste, die passt, wird genommen
            (f"[bold {s.main}]{strg} F[/] [{s.text}]{t('suche', sp)}[/]   [bold {s.main}]F4[/] [{s.text}]{t('aussehen', sp)}[/]   "
             f"[bold {s.main}]F7[/] [{s.text}]{t('animation', sp)} {an}[/]   [bold {s.main}]{strg} C[/] [{s.text}]{t('beenden', sp)}[/]",
             vip + trenner + uhr + trenner + f"[{s.main}]LIVE[/]"),
            (f"[bold {s.main}]{strg} F[/] [{s.text}]{t('suche', sp)}[/]  [bold {s.main}]F4[/] [{s.text}]{t('aussehen', sp)}[/]  "
             f"[bold {s.main}]F7[/] {an}  [bold {s.main}]{strg} C[/] [{s.text}]{t('beenden', sp)}[/]",
             vip + trenner + uhr),
            (f"[bold {s.main}]^F[/] ⌕  [bold {s.main}]F4[/] ◐  [bold {s.main}]F7[/] {an}  [bold {s.main}]^C[/] ✕", vip + "  " + uhr),
        ]
        breite = self.size.width or 160
        for links, rechts in varianten:
            links_t, rechts_t = Text.from_markup(links), Text.from_markup(rechts)
            if links_t.cell_len + rechts_t.cell_len + 4 <= breite:
                break
        luecke = max(2, breite - links_t.cell_len - rechts_t.cell_len - 2)
        return Text.assemble(" ", links_t, " " * luecke, rechts_t)


class Kachel(Static, can_focus=True):
    """Eine Kachel im Raster. Klick = markieren, zweiter Klick/Enter = öffnen."""

    class Geoeffnet(Message):
        def __init__(self, kachel: "Kachel") -> None:
            super().__init__()
            self.kachel = kachel

    class Markiert(Message):
        def __init__(self, kachel: "Kachel") -> None:
            super().__init__()
            self.kachel = kachel

    def __init__(self, nummer: str, titel: str, beschreibung: str, fuss: str,
                 *, vip: bool = False, gesperrt: bool = False, daten=None, **kw) -> None:
        super().__init__(**kw)
        self.nummer, self.titel, self.beschreibung, self.fuss = nummer, titel, beschreibung, fuss
        self.vip, self.gesperrt, self.daten = vip, gesperrt, daten
        if vip:
            self.add_class("vip")
        if gesperrt:
            self.add_class("gesperrt")

    def render(self) -> Text:
        cfg = app_cfg(self)
        s = schema(cfg.farbschema)
        akzent = GOLD if self.vip else s.main
        if self.gesperrt:
            akzent = s.gedimmt
        stern = f" [{akzent}]★ VIP[/]" if self.vip else ""
        schloss = " 🔒" if self.gesperrt else ""
        titel_farbe = s.gedimmt if self.gesperrt else s.text
        breite = max(10, self.content_size.width)
        beschr = self.beschreibung if len(self.beschreibung) <= breite else self.beschreibung[: breite - 1] + "…"
        return Text.from_markup(
            f"[bold {akzent}]{self.nummer}[/] [bold {titel_farbe}]{self.titel.upper()}[/]{stern}{schloss}\n"
            f"[{s.gedimmt if self.gesperrt else s.text}]{beschr}[/]\n"
            f"[{akzent}]{self.fuss}[/]"
        )

    def on_focus(self) -> None:
        self.post_message(self.Markiert(self))

    def on_click(self) -> None:
        if self.has_focus:
            self.post_message(self.Geoeffnet(self))
        else:
            self.focus()

    def key_enter(self) -> None:
        self.post_message(self.Geoeffnet(self))
