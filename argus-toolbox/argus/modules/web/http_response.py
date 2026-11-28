import time

from argus.core import netz
from argus.modules.web._basis import WebTool

TEXTE = {200: "OK", 201: "Erstellt", 204: "Kein Inhalt", 301: "Dauerhaft umgezogen", 302: "Vorübergehend umgezogen",
         303: "Siehe andere Adresse", 304: "Nicht geändert", 307: "Vorübergehend umgezogen", 308: "Dauerhaft umgezogen",
         400: "Fehlerhafte Anfrage", 401: "Anmeldung nötig", 403: "Verboten", 404: "Nicht gefunden",
         405: "Methode nicht erlaubt", 410: "Gelöscht", 429: "Zu viele Anfragen", 500: "Serverfehler",
         502: "Bad Gateway", 503: "Nicht verfügbar", 504: "Gateway-Zeitüberschreitung"}


class HttpResponse(WebTool):
    name = "HTTP Response"
    beschreibung = "Statuscode, Weiterleitungen, Antwortzeit"
    nr = 7

    def run(self, e):
        url = netz.url_pruefen(self.text(e, "url"))
        start = time.perf_counter()
        r = netz.http_get(url)
        ms = (time.perf_counter() - start) * 1000
        zeilen = []
        for i, schritt in enumerate(list(r.history) + [r], 1):
            ziel = f"  → {schritt.headers.get('location')}" if schritt.is_redirect else ""
            zeilen.append(f"{i}. {schritt.status_code} {TEXTE.get(schritt.status_code, '')}  {schritt.url}{ziel}")
        groesse = len(r.content)
        return "\n".join([
            f"Endgültig   {r.status_code} {TEXTE.get(r.status_code, '')}",
            f"Adresse     {r.url}",
            f"Weiterleit. {len(r.history)}",
            f"Antwortzeit {ms:.0f} ms (gesamt)",
            f"Größe       {groesse:,} Bytes".replace(",", "."),
            f"Typ         {r.headers.get('content-type', '?')}",
            f"Protokoll   {r.http_version}",
            "", "WEG", *zeilen])
