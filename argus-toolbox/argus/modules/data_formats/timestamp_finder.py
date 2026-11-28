import re
from datetime import datetime, timezone

from argus.core.tool import Feld, Tool

ISO = re.compile(r"\b\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?\b")
DE = re.compile(r"\b\d{1,2}\.\d{1,2}\.\d{4}(?:,?\s+\d{1,2}:\d{2}(?::\d{2})?)?\b")
UNIX = re.compile(r"(?<![\d.])(1\d{9}|[1-2]\d{12})(?![\d.])")


def _fmt(dt: datetime) -> str:
    lokal = dt.astimezone()
    return f"{dt.astimezone(timezone.utc):%Y-%m-%d %H:%M:%S} UTC  ·  {lokal:%d.%m.%Y %H:%M:%S} Ortszeit"


class TimestampFinder(Tool):
    name = "Timestamp Finder"
    beschreibung = "Zeitangaben im Text finden und umwandeln"
    hilfe = "Erkennt Unix-Zeit (Sekunden/Millisekunden), ISO-8601 und deutsche Datumsangaben."
    kategorie, nr = "01", 13
    felder = [Feld("text", "Text (z. B. ein Log)", art="mehrzeilig")]

    def run(self, e):
        s = self.text(e, "text")
        funde = []
        for m in UNIX.finditer(s):
            zahl = int(m.group(1))
            ms = zahl > 10**11
            dt = datetime.fromtimestamp(zahl / 1000 if ms else zahl, tz=timezone.utc)
            funde.append((m.start(), m.group(1), "Unix" + (" ms" if ms else ""), _fmt(dt)))
        for m in ISO.finditer(s):
            roh = m.group(0).replace("Z", "+00:00")
            if re.search(r"[+-]\d{4}$", roh):
                roh = roh[:-2] + ":" + roh[-2:]
            try:
                dt = datetime.fromisoformat(roh.replace(" ", "T"))
            except ValueError:
                continue
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
                art = "ISO (ohne Zone → UTC)"
            else:
                art = "ISO"
            funde.append((m.start(), m.group(0), art, _fmt(dt)))
        for m in DE.finditer(s):
            roh = re.sub(r",?\s+", " ", m.group(0))
            for f in ("%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M", "%d.%m.%Y"):
                try:
                    dt = datetime.strptime(roh, f).astimezone()
                    funde.append((m.start(), m.group(0), "Deutsch (Ortszeit)", _fmt(dt)))
                    break
                except ValueError:
                    continue
        if not funde:
            return "Keine Zeitangaben gefunden."
        funde.sort()
        return "\n".join(f"{roh:<28} {art:<22} → {lesbar}" for _, roh, art, lesbar in funde)
