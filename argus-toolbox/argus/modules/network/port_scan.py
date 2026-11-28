import ipaddress
import socket
import time

from argus.core import netz
from argus.core.tool import Feld, Tool, ToolFehler

GAENGIG = {21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP", 110: "POP3",
           135: "RPC", 139: "NetBIOS", 143: "IMAP", 443: "HTTPS", 445: "SMB", 465: "SMTPS",
           587: "SMTP-Submission", 993: "IMAPS", 995: "POP3S", 1433: "MSSQL", 1883: "MQTT",
           3306: "MySQL", 3389: "Remotedesktop", 5432: "PostgreSQL", 5900: "VNC", 6379: "Redis",
           8080: "HTTP-Alt", 8443: "HTTPS-Alt", 25565: "Minecraft", 27017: "MongoDB"}
MAX_PORTS = 1024
PAUSE = 0.01


def ist_lokal(ip: str) -> bool:
    a = ipaddress.ip_address(ip)
    if a.is_loopback:
        return True
    if a.version == 4:
        return any(a in ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
    return a.is_private and not a.is_global


def ports_lesen(text: str) -> list[int]:
    text = (text or "").strip().lower()
    if text in ("", "gängig", "gaengig", "common"):
        return sorted(GAENGIG)
    ports: set[int] = set()
    for teil in text.replace(" ", "").split(","):
        if not teil:
            continue
        if "-" in teil:
            a, b = teil.split("-", 1)
            if not (a.isdigit() and b.isdigit()):
                raise ToolFehler(f"Ungültiger Bereich „{teil}“.")
            a, b = int(a), int(b)
            if a > b:
                a, b = b, a
            if b - a + 1 > MAX_PORTS:
                raise ToolFehler(f"Höchstens {MAX_PORTS} Ports auf einmal.")
            ports.update(range(a, b + 1))
        elif teil.isdigit():
            ports.add(int(teil))
        else:
            raise ToolFehler(f"Ungültiger Port „{teil}“.")
    if any(not 1 <= p <= 65535 for p in ports):
        raise ToolFehler("Ports gehen von 1 bis 65535.")
    if len(ports) > MAX_PORTS:
        raise ToolFehler(f"Höchstens {MAX_PORTS} Ports auf einmal.")
    return sorted(ports)


def offen(ip: str, port: int, timeout: float) -> bool:
    fam = socket.AF_INET6 if ":" in ip else socket.AF_INET
    with socket.socket(fam, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((ip, port)) == 0


class PortScan(Tool):
    name = "Port Scan"
    beschreibung = "Gängige TCP-Ports prüfen (nur eigene Geräte)"
    hilfe = ("Erlaubt: localhost und Heimnetz (192.168.x, 10.x, 172.16–31.x). Andere Ziele nur, "
             "wenn du bestätigst, dass es dein Gerät ist oder du Erlaubnis hast. Max. 1024 Ports.")
    kategorie, nr = "02", 4
    netz = True
    felder = [Feld("ziel", "Ziel (IP oder Host)", standard="127.0.0.1"),
              Feld("ports", "Ports (leer = gängige, z. B. 1-1024 oder 22,80,443)", standard="", pflicht=False),
              Feld("erlaubnis", "Das ist mein eigenes Gerät / ich habe Erlaubnis", art="schalter",
                   standard=False, pflicht=False)]

    def run(self, e):
        host = netz.host_pruefen(self.text(e, "ziel"))
        try:
            ip = str(ipaddress.ip_address(host))
        except ValueError:
            try:
                ip = socket.gethostbyname(host)
            except OSError:
                raise ToolFehler(f"„{host}“ nicht gefunden.")
        if not ist_lokal(ip) and not e.get("erlaubnis"):
            raise ToolFehler(f"{ip} ist kein Gerät in deinem Heimnetz. Nur scannen, wenn es dein eigenes "
                             "Gerät ist oder du Erlaubnis hast – dann den Schalter unten einschalten.")
        ports = ports_lesen(e.get("ports", ""))
        timeout = 0.3 if ist_lokal(ip) else 0.8
        start = time.monotonic()
        gefunden = []
        for p in ports:
            if offen(ip, p, timeout):
                gefunden.append(p)
            time.sleep(PAUSE)
        dauer = time.monotonic() - start
        kopf = f"{ip}: {len(ports)} Ports geprüft in {dauer:.1f} s"
        if not gefunden:
            return kopf + "\n\nKeine offenen Ports gefunden."
        return kopf + "\n\nOFFEN\n" + "\n".join(f"  {p:<6} {GAENGIG.get(p, '')}" for p in gefunden)
