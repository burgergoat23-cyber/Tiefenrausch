import re
from datetime import datetime, timezone

from argus.core.tool import Feld, Tool, ToolFehler


def lese(s: str) -> datetime:
    s = s.strip()
    if s.lower() in ("", "jetzt", "now"):
        return datetime.now(timezone.utc)
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        z = float(s)
        if abs(z) > 1e11:
            z /= 1000  # Millisekunden
        return datetime.fromtimestamp(z, tz=timezone.utc)
    roh = s.replace("Z", "+00:00").replace(" UTC", "+00:00")
    try:
        dt = datetime.fromisoformat(roh)
        return dt if dt.tzinfo else dt.astimezone()  # ohne Zone = Ortszeit
    except ValueError:
        pass
    for f in ("%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M", "%d.%m.%Y"):
        try:
            return datetime.strptime(s, f).astimezone()
        except ValueError:
            continue
    raise ToolFehler("Zeit nicht erkannt. Beispiele: 1700000000 · 2026-11-28 14:30 · 28.11.2026 14:30 · jetzt")


class TimeConvert(Tool):
    name = "Time Convert"
    beschreibung = "UTC ↔ Unix-Zeit ↔ Ortszeit"
    hilfe = "Leer lassen oder „jetzt“ = aktuelle Zeit. Datum ohne Zeitzone gilt als Ortszeit."
    kategorie, nr = "04", 7
    felder = [Feld("zeit", "Zeit", standard="jetzt", pflicht=False)]

    def run(self, e):
        dt = lese(str(e.get("zeit") or ""))
        utc = dt.astimezone(timezone.utc)
        lokal = dt.astimezone()
        return "\n".join([
            f"Unix (s)     {int(utc.timestamp())}",
            f"Unix (ms)    {int(utc.timestamp() * 1000)}",
            f"UTC          {utc:%Y-%m-%d %H:%M:%S} UTC",
            f"ISO 8601     {utc.isoformat().replace('+00:00', 'Z')}",
            f"Ortszeit     {lokal:%d.%m.%Y %H:%M:%S} ({lokal.tzname()})",
            f"Wochentag    {['Montag','Dienstag','Mittwoch','Donnerstag','Freitag','Samstag','Sonntag'][lokal.weekday()]}",
        ])
