"""Gemeinsame Netz-Helfer: HTTP, DNS, System-Befehle.

Tests ersetzen ``TRANSPORT`` (httpx.MockTransport), ``dns_abfrage`` bzw.
``befehl`` durch feste Beispielantworten – so laufen sie auch offline.
"""
from __future__ import annotations

import ipaddress
import re
import subprocess
import sys
import time

from argus import VERSION
from argus.core.tool import ToolFehler

USER_AGENT = f"ARGUS-Toolbox/{VERSION}"
TIMEOUT = 10.0
TRANSPORT = None  # für Tests: httpx.MockTransport

HOST_RE = re.compile(r"^(?=.{1,253}$)([A-Za-z0-9_](?:[A-Za-z0-9_-]{0,61}[A-Za-z0-9])?\.)*[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.?$")


# ---------------------------------------------------------------- Eingaben
def host_pruefen(roh: str) -> str:
    """Hostname oder IP säubern (auch aus einer URL) – schützt Befehle vor Unsinn."""
    s = (roh or "").strip()
    s = re.sub(r"^[a-z]+://", "", s, flags=re.I).split("/")[0].split("?")[0]
    if s.startswith("[") and "]" in s:  # [IPv6]:port
        s = s[1:s.index("]")]
    elif s.count(":") == 1:
        s = s.split(":")[0]
    if not s:
        raise ToolFehler("Bitte einen Hostnamen oder eine IP eingeben.")
    try:
        return str(ipaddress.ip_address(s))
    except ValueError:
        pass
    if not HOST_RE.match(s):
        raise ToolFehler(f"„{s}“ ist kein gültiger Hostname.")
    return s.rstrip(".").lower()


def domain_pruefen(roh: str) -> str:
    s = host_pruefen(roh)
    try:
        ipaddress.ip_address(s)
    except ValueError:
        if "." not in s:
            raise ToolFehler("Bitte eine Domain mit Endung eingeben, z. B. example.com.")
        return s
    raise ToolFehler("Hier wird eine Domain gebraucht, keine IP-Adresse.")


# ---------------------------------------------------------------- HTTP
def http_get(url: str, *, folgen: bool = True, headers: dict | None = None):
    import httpx

    kopf = {"User-Agent": USER_AGENT, "Accept": "*/*"}
    kopf.update(headers or {})
    try:
        with httpx.Client(timeout=TIMEOUT, follow_redirects=folgen, headers=kopf, transport=TRANSPORT) as c:
            return c.get(url)
    except httpx.TimeoutException:
        raise ToolFehler("Zeitüberschreitung – der Server antwortet nicht (10 s).")
    except httpx.ProxyError:
        raise ToolFehler("Verbindung wurde von einem Proxy/Netzwerk blockiert.")
    except httpx.ConnectError as e:
        if "Name or service not known" in str(e) or "getaddrinfo" in str(e) or "nodename" in str(e):
            raise ToolFehler("Server nicht gefunden – Adresse falsch oder kein Internet.")
        raise ToolFehler("Keine Verbindung – kein Internet oder Server nicht erreichbar.")
    except httpx.HTTPError as e:
        raise ToolFehler(f"Netzwerkfehler: {e}")


def http_post_json(url: str, daten: dict):
    import httpx

    try:
        with httpx.Client(timeout=TIMEOUT, headers={"User-Agent": USER_AGENT}, transport=TRANSPORT) as c:
            r = c.post(url, json=daten)
    except httpx.TimeoutException:
        raise ToolFehler("Zeitüberschreitung – der Server antwortet nicht (10 s).")
    except httpx.HTTPError:
        raise ToolFehler("Keine Verbindung – kein Internet oder Server nicht erreichbar.")
    if r.status_code == 429:
        raise ToolFehler("Zu viele Anfragen – bitte kurz warten und nochmal versuchen.")
    if r.status_code >= 400:
        raise ToolFehler(f"Server antwortet mit Fehler {r.status_code}.")
    try:
        return r.json()
    except ValueError:
        raise ToolFehler("Antwort des Servers ist kein gültiges JSON.")


def url_pruefen(roh: str) -> str:
    """Ergänzt https:// und erlaubt nur http/https-Adressen."""
    from urllib.parse import urlsplit

    s = (roh or "").strip()
    if not s:
        raise ToolFehler("Bitte eine Adresse eingeben, z. B. example.com")
    if "://" not in s:
        s = "https://" + s
    teile = urlsplit(s)
    if teile.scheme.lower() not in ("http", "https"):
        raise ToolFehler("Nur http:// und https:// Adressen sind erlaubt.")
    host_pruefen(teile.hostname or "")
    return s


def http_json(url: str, **kw):
    r = http_get(url, **kw)
    if r.status_code == 429:
        raise ToolFehler("Zu viele Anfragen – bitte kurz warten und nochmal versuchen.")
    if r.status_code >= 400:
        raise ToolFehler(f"Server antwortet mit Fehler {r.status_code}.")
    try:
        return r.json()
    except ValueError:
        raise ToolFehler("Antwort des Servers ist kein gültiges JSON.")


# ---------------------------------------------------------------- DNS
class Drossel:
    """Höchstens eine Anfrage pro ``abstand`` Sekunden (z. B. Roblox)."""

    def __init__(self, abstand: float) -> None:
        self.abstand, self.letzte = abstand, 0.0

    def warte(self) -> None:
        rest = self.abstand - (time.monotonic() - self.letzte)
        if rest > 0:
            time.sleep(rest)
        self.letzte = time.monotonic()


def dns_abfrage(name: str, typ: str) -> list[str]:
    """Liefert die Einträge als Text. Leere Liste = keine Einträge dieses Typs."""
    import dns.exception
    import dns.resolver
    import dns.reversename

    try:
        if typ == "PTR":
            name = dns.reversename.from_address(name).to_text()
        antwort = dns.resolver.resolve(name, typ, lifetime=TIMEOUT)
        return [r.to_text() for r in antwort]
    except dns.resolver.NXDOMAIN:
        raise ToolFehler(f"Domain „{name}“ nicht gefunden.")
    except dns.resolver.NoAnswer:
        return []
    except dns.resolver.NoNameservers:
        raise ToolFehler("Kein DNS-Server antwortet – kein Internet?")
    except dns.exception.Timeout:
        raise ToolFehler("DNS-Zeitüberschreitung – kein Internet?")
    except dns.resolver.NoResolverConfiguration:
        raise ToolFehler("Kein DNS-Server eingerichtet – kein Internet?")


# ---------------------------------------------------------------- Befehle
WINDOWS = sys.platform == "win32"


def befehl(args: list[str], timeout: float = 60) -> str:
    """Führt ein System-Programm aus (ohne Shell) und gibt die Ausgabe zurück."""
    try:
        p = subprocess.run(args, capture_output=True, timeout=timeout,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except FileNotFoundError:
        raise ToolFehler(f"Das Programm „{args[0]}“ ist auf diesem Rechner nicht vorhanden.")
    except subprocess.TimeoutExpired:
        raise ToolFehler("Der Befehl hat zu lange gedauert und wurde abgebrochen.")
    roh = p.stdout + p.stderr
    for enc in (("cp850", "utf-8") if WINDOWS else ("utf-8", "cp850")):
        try:
            return roh.decode(enc)
        except UnicodeDecodeError:
            continue
    return roh.decode("utf-8", errors="replace")
