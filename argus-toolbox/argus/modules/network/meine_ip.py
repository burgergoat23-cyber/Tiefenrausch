import socket

from argus.core import netz
from argus.core.tool import Ergebnis, Tool


def lokale_ip() -> str:
    """Lokale IP über eine UDP-„Verbindung“ – dabei wird kein Paket gesendet."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class MeineIp(Tool):
    name = "Meine IP"
    beschreibung = "Öffentliche und lokale IP anzeigen"
    hilfe = "Die öffentliche IP wird bei api.ipify.org abgefragt (nur diese eine Anfrage)."
    kategorie, nr = "02", 1
    netz = True
    felder = []

    def run(self, e):
        lokal = lokale_ip()
        zeilen = [f"Lokal (im Heimnetz)   {lokal}", f"Rechnername           {socket.gethostname()}"]
        warnung = None
        try:
            oeff = netz.http_json("https://api.ipify.org?format=json")["ip"]
            zeilen.insert(0, f"Öffentlich (Internet) {oeff}")
        except Exception as err:
            warnung = f"Öffentliche IP nicht abrufbar: {err}"
        return Ergebnis("\n".join(zeilen), warnung=warnung)
