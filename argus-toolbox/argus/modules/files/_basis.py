from argus.core.tool import Feld, Tool

DATEI = Feld("datei", "Datei (Pfad)", art="datei", hinweis="Datei ins Fenster ziehen oder Pfad einfügen")
ORDNER = Feld("ordner", "Ordner (Pfad)", art="ordner", hinweis="Ordner ins Fenster ziehen oder Pfad einfügen")


class DateiTool(Tool):
    kategorie = "07"
    vip = True
    felder = [DATEI]
