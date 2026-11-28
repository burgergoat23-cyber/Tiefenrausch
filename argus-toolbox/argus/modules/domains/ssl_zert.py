import socket
import ssl
from datetime import datetime, timezone

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler


def zertifikat_holen(host: str, port: int = 443) -> dict:
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=netz.TIMEOUT) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as s:
                return s.getpeercert()
    except ssl.SSLCertVerificationError as err:
        raise ToolFehler(f"Zertifikat ist NICHT vertrauenswürdig: {err.verify_message}")
    except socket.gaierror:
        raise ToolFehler(f"„{host}“ nicht gefunden – Name falsch oder kein Internet.")
    except (TimeoutError, socket.timeout):
        raise ToolFehler("Zeitüberschreitung – der Server antwortet nicht.")
    except ConnectionRefusedError:
        raise ToolFehler(f"Port {port} ist geschlossen (kein HTTPS?).")
    except ssl.SSLError as err:
        raise ToolFehler(f"SSL-Fehler: {err.reason or err}")


def name_aus(feld) -> str:
    werte = dict(x[0] for x in feld)
    return werte.get("organizationName") or werte.get("commonName") or "?"


def auswerten(cert: dict, jetzt: datetime | None = None) -> str:
    jetzt = jetzt or datetime.now(timezone.utc)
    bis = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), tz=timezone.utc)
    von = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notBefore"]), tz=timezone.utc)
    tage = (bis - jetzt).days
    namen = [v for k, v in cert.get("subjectAltName", []) if k == "DNS"]
    status = "ABGELAUFEN ✖" if tage < 0 else f"gültig ✔ (noch {tage} Tage)" if tage > 14 else f"läuft bald ab ⚠ (noch {tage} Tage)"
    zeilen = [f"Status       {status}",
              f"Ausgestellt  für {name_aus(cert.get('subject', []))}",
              f"Aussteller   {name_aus(cert.get('issuer', []))}",
              f"Gültig von   {von:%d.%m.%Y}",
              f"Gültig bis   {bis:%d.%m.%Y}",
              f"Namen ({len(namen)})   " + ", ".join(namen[:20]) + (" …" if len(namen) > 20 else "")]
    return "\n".join(zeilen)


class SslZertifikat(Tool):
    name = "SSL-Zertifikat"
    beschreibung = "Aussteller, gültig bis, für welche Namen"
    kategorie, nr = "03", 7
    netz = True
    felder = [Feld("host", "Domain", hinweis="z. B. example.com"),
              Feld("port", "Port", art="zahl", standard=443)]

    def run(self, e):
        host = netz.host_pruefen(self.text(e, "host"))
        port = int(e.get("port") or 443)
        return f"{host}:{port}\n\n" + auswerten(zertifikat_holen(host, port))
