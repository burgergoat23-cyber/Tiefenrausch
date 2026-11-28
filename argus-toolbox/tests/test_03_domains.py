from datetime import datetime, timezone

from conftest import lauf

RDAP_EXAMPLE = {
    "ldhName": "EXAMPLE.COM",
    "status": ["client delete prohibited", "client transfer prohibited"],
    "events": [{"eventAction": "registration", "eventDate": "1995-08-14T04:00:00Z"},
               {"eventAction": "expiration", "eventDate": "2027-08-13T04:00:00Z"},
               {"eventAction": "last changed", "eventDate": "2026-08-14T07:01:39Z"}],
    "entities": [{"roles": ["registrar"], "handle": "376",
                  "vcardArray": ["vcard", [["version", {}, "text", "4.0"], ["fn", {}, "text", "RESERVED-Internet Assigned Numbers Authority"]]]}],
    "nameservers": [{"ldhName": "A.IANA-SERVERS.NET"}, {"ldhName": "B.IANA-SERVERS.NET"}],
}


def beispiel(fake_dns):
    fake_dns[("example.com", "MX")] = ["20 mx2.example.com.", "10 mx1.example.com."]
    fake_dns[("example.com", "TXT")] = ['"v=spf1 -all"', '"google-site-verification=abc"']
    fake_dns[("_dmarc.example.com", "TXT")] = ['"v=DMARC1; p=reject"']
    fake_dns[("example.com", "NS")] = ["b.iana-servers.net.", "a.iana-servers.net."]
    fake_dns[("example.com", "A")] = ["93.184.215.14"]
    fake_dns[("www.example.com", "CNAME")] = ["example.com."]


def test_mx(fake_dns):
    beispiel(fake_dns)
    t = lauf("MxEintraege", domain="example.com").text
    assert t.index("mx1.example.com") < t.index("mx2.example.com")
    assert "Priorität 10" in t


def test_txt(fake_dns):
    beispiel(fake_dns)
    t = lauf("TxtEintraege", domain="example.com").text
    assert "SPF    vorhanden" in t and "DMARC  v=DMARC1; p=reject" in t
    assert "Inhaber-Bestätigung" in t


def test_ns(fake_dns):
    beispiel(fake_dns)
    assert lauf("NsEintraege", domain="example.com").text.endswith("a.iana-servers.net\nb.iana-servers.net")


def test_cname(fake_dns):
    beispiel(fake_dns)
    assert "→ example.com" in lauf("CnameEintrag", domain="www.example.com").text
    assert "keine CNAME" in lauf("CnameEintrag", domain="example.com").text


def test_alle(fake_dns):
    beispiel(fake_dns)
    t = lauf("AlleEintraege", domain="example.com").text
    assert "A      93.184.215.14" in t and "MX     10 mx1" in t and "CAA    –" in t
    assert "nicht gefunden" in lauf("AlleEintraege", domain="nix.example").warnung


def test_whois_rdap(fake_http):
    fake_http["https://rdap.org/domain/example.com"] = (200, RDAP_EXAMPLE)
    t = lauf("WhoisRdap", domain="example.com").text
    assert "Erstellt    1995-08-14" in t and "Läuft ab    2027-08-13" in t
    assert "Internet Assigned Numbers Authority" in t and "a.iana-servers.net" in t


def test_whois_fehler(fake_http):
    fake_http["https://rdap.org/domain/frei-xyz.com"] = (404, "")
    assert "nicht registriert" in lauf("WhoisRdap", domain="frei-xyz.com").warnung
    assert "nicht gefunden" in lauf("WhoisRdap", domain="ohne-netz.com").warnung  # kein Internet


def test_ssl_zertifikat_auswerten(monkeypatch):
    from argus.modules.domains import ssl_zert
    cert = {"subject": ((("commonName", "example.com"),),),
            "issuer": ((("countryName", "US"),), (("organizationName", "DigiCert Inc"),)),
            "notBefore": "Jan 15 00:00:00 2026 GMT", "notAfter": "Jan 15 23:59:59 2027 GMT",
            "subjectAltName": (("DNS", "example.com"), ("DNS", "www.example.com"))}
    monkeypatch.setattr(ssl_zert, "zertifikat_holen", lambda h, p=443: cert)
    t = lauf("SslZertifikat", host="example.com").text
    assert "DigiCert Inc" in t and "15.01.2027" in t and "www.example.com" in t
    alt = ssl_zert.auswerten(cert, datetime(2027, 3, 1, tzinfo=timezone.utc))
    assert "ABGELAUFEN" in alt


def test_domain_verfuegbar(fake_http):
    fake_http["https://rdap.org/domain/example.com"] = (200, RDAP_EXAMPLE)
    fake_http["https://rdap.org/domain/argus-frei-12345.com"] = (404, "")
    assert "VERGEBEN" in lauf("DomainVerfuegbar", domain="example.com").text
    assert "FREI" in lauf("DomainVerfuegbar", domain="argus-frei-12345.com").text
