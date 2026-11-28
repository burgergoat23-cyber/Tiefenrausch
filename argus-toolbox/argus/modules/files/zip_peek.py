import zipfile
from datetime import datetime

from argus.core import dateien
from argus.core.tool import ToolFehler
from argus.modules.files._basis import DateiTool


class ZipPeek(DateiTool):
    name = "ZIP Peek"
    beschreibung = "Inhalt eines ZIP anzeigen, ohne zu entpacken"
    nr = 4

    def run(self, e):
        p = dateien.pfad(self.text(e, "datei"))
        try:
            z = zipfile.ZipFile(p)
        except zipfile.BadZipFile:
            raise ToolFehler("Das ist keine gültige ZIP-Datei.")
        with z:
            infos = z.infolist()
            gesamt = sum(i.file_size for i in infos)
            gepackt = sum(i.compress_size for i in infos)
            warn = []
            zeilen = []
            for i in infos[:500]:
                datum = datetime(*i.date_time).strftime("%d.%m.%Y %H:%M")
                schloss = " 🔒" if i.flag_bits & 0x1 else ""
                zeilen.append(f"{dateien.groesse(i.file_size):>10}  {datum}  {i.filename}{schloss}")
                if i.filename.startswith("/") or ".." in i.filename.replace("\\", "/").split("/"):
                    warn.append(f"Gefährlicher Pfad: {i.filename}")
                if i.filename.lower().endswith((".exe", ".scr", ".bat", ".cmd", ".vbs", ".js", ".ps1", ".lnk")):
                    warn.append(f"Ausführbare Datei: {i.filename}")
            kopf = [f"{p.name}: {len(infos)} Einträge",
                    f"Entpackt {dateien.groesse(gesamt)}, gepackt {dateien.groesse(gepackt)}"]
            if gepackt and gesamt / gepackt > 100 and gesamt > 100e6:
                warn.append("Extrem hohe Kompression – mögliche „ZIP-Bombe“. Nicht entpacken!")
            if any(i.flag_bits & 0x1 for i in infos):
                kopf.append("Passwortgeschützt (🔒)")
            if len(infos) > 500:
                zeilen.append(f"… und {len(infos) - 500} weitere")
            if warn:
                kopf += ["", "ACHTUNG", *("  ⚠ " + w for w in dict.fromkeys(warn))]
            return "\n".join(kopf + [""] + zeilen)
