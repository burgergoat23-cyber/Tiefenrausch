import socket
import threading

import pytest

from argus.core import netz
from conftest import lauf

PING_WIN_DE = """
Ping wird ausgeführt für 1.1.1.1 mit 32 Bytes Daten:
Antwort von 1.1.1.1: Bytes=32 Zeit=12ms TTL=57
Antwort von 1.1.1.1: Bytes=32 Zeit=14ms TTL=57
Zeitüberschreitung der Anforderung.
Antwort von 1.1.1.1: Bytes=32 Zeit=10ms TTL=57

Ping-Statistik für 1.1.1.1:
    Pakete: Gesendet = 4, Empfangen = 3, Verloren = 1
"""
PING_LINUX = """PING 1.1.1.1 (1.1.1.1) 56(84) bytes of data.
64 bytes from 1.1.1.1: icmp_seq=1 ttl=57 time=11.2 ms
64 bytes from 1.1.1.1: icmp_seq=2 ttl=57 time=9.8 ms
--- 1.1.1.1 ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1001ms
"""
TRACERT_WIN = """
Routenverfolgung zu 1.1.1.1 über maximal 20 Hops

  1    <1 ms    <1 ms    <1 ms  192.168.178.1
  2     8 ms     7 ms     8 ms  100.64.0.1
  3     *        *        *     Zeitüberschreitung der Anforderung.
  4    12 ms    11 ms    12 ms  1.1.1.1

Ablaufverfolgung beendet.
"""


def test_meine_ip(fake_http):
    fake_http["https://api.ipify.org"] = (200, {"ip": "203.0.113.7"})
    r = lauf("MeineIp")
    assert "Öffentlich (Internet) 203.0.113.7" in r.text and "Lokal" in r.text
    assert fake_http["_anfragen"][1][0].headers["user-agent"].startswith("ARGUS-Toolbox")


def test_meine_ip_ohne_internet(fake_http):
    r = lauf("MeineIp")  # keine Antwort hinterlegt → Verbindungsfehler
    assert "Lokal" in r.text and "nicht abrufbar" in r.warnung


def test_dns_lookup(fake_dns):
    fake_dns[("example.com", "A")] = ["93.184.215.14"]
    fake_dns[("example.com", "AAAA")] = ["2606:2800:21f:cb07:6820:80da:af6b:8b2c"]
    t = lauf("DnsLookup", domain="https://Example.com/pfad").text
    assert "A     93.184.215.14" in t and "AAAA  2606:" in t
    assert "nicht gefunden" in lauf("DnsLookup", domain="gibtsnicht.example").warnung
    assert lauf("DnsLookup", domain="kein host!").warnung


def test_traceroute(fake_befehl, monkeypatch):
    monkeypatch.setattr(netz, "WINDOWS", True)
    fake_befehl["text"] = TRACERT_WIN
    t = lauf("Traceroute", ziel="1.1.1.1", hops="20").text
    assert "4 Sprünge" in t and "192.168.178.1" in t
    assert fake_befehl["aufrufe"][0][:2] == ["tracert", "-d"]
    assert lauf("Traceroute", ziel="1.1.1.1; rm -rf /").warnung  # keine Befehls-Tricks


def test_ping_windows_deutsch(fake_befehl, monkeypatch):
    monkeypatch.setattr(netz, "WINDOWS", True)
    fake_befehl["text"] = PING_WIN_DE
    t = lauf("PingTest", ziel="1.1.1.1", anzahl="4").text
    assert "3 von 4" in t and "25 % Verlust" in t and "Minimum     10.0 ms" in t
    assert fake_befehl["aufrufe"][0][:3] == ["ping", "-n", "4"]


def test_ping_linux(fake_befehl, monkeypatch):
    monkeypatch.setattr(netz, "WINDOWS", False)
    fake_befehl["text"] = PING_LINUX
    t = lauf("PingTest", ziel="1.1.1.1", anzahl="2").text
    assert "2 von 2" in t and "Durchschnitt 10.5 ms" in t
    fake_befehl["text"] = "100% packet loss"
    assert "antwortet nicht" in lauf("PingTest", ziel="10.9.9.9").warnung


@pytest.fixture
def lokaler_server():
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(5)
    port = srv.getsockname()[1]
    stop = threading.Event()

    def annehmen():
        srv.settimeout(0.2)
        while not stop.is_set():
            try:
                srv.accept()[0].close()
            except OSError:
                pass

    th = threading.Thread(target=annehmen, daemon=True)
    th.start()
    yield port
    stop.set()
    th.join()
    srv.close()


def test_port_scan_lokal(lokaler_server, monkeypatch):
    from argus.modules.network import port_scan
    monkeypatch.setattr(port_scan, "PAUSE", 0)
    p = lokaler_server
    t = lauf("PortScan", ziel="127.0.0.1", ports=f"{p - 2}-{p + 2}").text
    assert "5 Ports geprüft" in t and f"  {p}" in t


def test_port_scan_regeln():
    w = lauf("PortScan", ziel="8.8.8.8", ports="80").warnung
    assert "Heimnetz" in w and "Erlaubnis" in w
    assert "1024" in lauf("PortScan", ziel="127.0.0.1", ports="1-2000").warnung
    assert lauf("PortScan", ziel="127.0.0.1", ports="abc").warnung
    from argus.modules.network.port_scan import ist_lokal
    assert ist_lokal("192.168.1.5") and ist_lokal("172.20.0.1") and ist_lokal("10.1.2.3")
    assert not ist_lokal("172.32.0.1") and not ist_lokal("8.8.8.8")


def test_ip_profile():
    t = lauf("IpProfile", ip="192.168.1.20").text
    assert "Privat" in t and "Klasse      C" in t and "IPv4" in t
    assert "Öffentlich" in lauf("IpProfile", ip="8.8.8.8").text
    assert "IPv6" in lauf("IpProfile", ip="2001:4860::8888").text
    assert lauf("IpProfile", ip="300.1.1.1").warnung


def test_subnet_calc():
    t = lauf("SubnetCalc", netz="192.168.1.77/26").text
    assert "Netz          192.168.1.64/26" in t
    assert "Maske         255.255.255.192" in t
    assert "Erste Adresse 192.168.1.65" in t and "Letzte Adr.   192.168.1.126" in t
    assert "Nutzbare Hosts 62" in t
    assert "Netz          10.0.0.0/16" in lauf("SubnetCalc", netz="10.0.3.4 255.255.0.0").text


def test_rdns_lookup(fake_dns):
    fake_dns[("8.8.8.8", "PTR")] = ["dns.google."]
    assert lauf("RdnsLookup", ip="8.8.8.8").text.endswith("dns.google")
    assert "Kein Name" in lauf("RdnsLookup", ip="10.0.0.1").text


def test_cidr_check():
    assert "B liegt komplett in A" in lauf("CidrCheck", a="10.0.0.0/16", b="10.0.5.0/24").text
    assert "Kein Überlappen" in lauf("CidrCheck", a="10.0.0.0/24", b="10.0.1.0/24").text
    assert "A liegt komplett in B" in lauf("CidrCheck", a="10.0.0.7", b="10.0.0.0/8").text
