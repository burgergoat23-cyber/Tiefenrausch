from argus.core.tool import Feld, Tool

URL = Feld("url", "Adresse (URL)", hinweis="z. B. example.com")


class WebTool(Tool):
    kategorie = "05"
    vip = True
    netz = True
    felder = [URL]
