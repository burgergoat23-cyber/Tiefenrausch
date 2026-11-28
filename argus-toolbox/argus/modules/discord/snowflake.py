from datetime import datetime, timezone

from argus.core.tool import Feld, Tool, ToolFehler

DISCORD_EPOCH = 1420070400000  # 1.1.2015 in ms


class SnowflakeDecode(Tool):
    name = "Snowflake Decode"
    beschreibung = "Erstellungsdatum aus einer Discord-ID (offline)"
    hilfe = "Jede Discord-ID (Nutzer, Server, Nachricht, Kanal) enthält den Zeitpunkt, an dem sie erstellt wurde."
    kategorie, nr, vip = "08", 2, True
    felder = [Feld("id", "Discord-ID", hinweis="z. B. 175928847299117063")]

    def run(self, e):
        roh = "".join(ch for ch in self.text(e, "id") if ch.isdigit())
        if not roh or not 15 <= len(roh) <= 20:
            raise ToolFehler("Eine Discord-ID ist eine Zahl mit 17–20 Ziffern (Rechtsklick → „ID kopieren“).")
        n = int(roh)
        ms = (n >> 22) + DISCORD_EPOCH
        dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
        if dt > datetime.now(timezone.utc):
            raise ToolFehler("Diese ID liegt in der Zukunft – vermutlich keine echte Discord-ID.")
        alter = datetime.now(timezone.utc) - dt
        return "\n".join([
            f"ID           {n}",
            f"Erstellt     {dt:%d.%m.%Y %H:%M:%S} UTC",
            f"Ortszeit     {dt.astimezone():%d.%m.%Y %H:%M:%S}",
            f"Alter        {alter.days // 365} Jahre, {alter.days % 365} Tage",
            f"Unix (ms)    {ms}",
            f"Worker       {(n >> 17) & 0x1F}",
            f"Prozess      {(n >> 12) & 0x1F}",
            f"Zähler       {n & 0xFFF}",
        ])
