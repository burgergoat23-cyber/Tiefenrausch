import json

from conftest import lauf

JWT = ("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
       "eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ."
       "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c")


def test_json_pretty():
    r = lauf("JsonPretty", json='{"b":1,"a":[1,2]}', sortieren=True)
    assert r.warnung is None
    assert r.text.splitlines()[1] == '  "a": ['


def test_json_pretty_fehler():
    r = lauf("JsonPretty", json='{"a":}')
    assert r.warnung and "Kein gültiges JSON" in r.warnung


def test_json_minify():
    assert lauf("JsonMinify", json='{\n "a": 1,\n "b": [1, 2]\n}').text == '{"a":1,"b":[1,2]}'


def test_jwt_decode():
    r = lauf("JwtDecode", jwt=JWT)
    assert "John Doe" in r.text and "HS256" in r.text
    assert "NICHT geprüft" in r.warnung
    assert "2018-01-18" in r.text  # iat lesbar


def test_jwt_kaputt():
    assert "drei Teile" in lauf("JwtDecode", jwt="abc.def").warnung


def test_url_codec():
    assert lauf("UrlCodec", richtung="Encode", text="a b&c=ü").text == "a%20b%26c%3D%C3%BC"
    assert lauf("UrlCodec", richtung="Decode", text="a%20b+c%C3%BC").text == "a b cü"


def test_hex_codec():
    assert lauf("HexCodec", richtung="Encode", text="Hi").text == "48 69"
    assert lauf("HexCodec", richtung="Decode", text="0x48 0x69 c3:bc").text == "Hiü"
    assert lauf("HexCodec", richtung="Decode", text="4G").warnung


def test_html_codec():
    assert lauf("HtmlCodec", richtung="Escape", text='<a href="x">').text == "&lt;a href=&quot;x&quot;&gt;"
    assert lauf("HtmlCodec", richtung="Unescape", text="&lt;b&gt; &amp; &euro;").text == "<b> & €"


def test_base64_codec():
    assert lauf("Base64Codec", richtung="Encode", text="Grüße").text == "R3LDvMOfZQ=="
    assert lauf("Base64Codec", richtung="Decode", text="R3LDvMOfZQ").text == "Grüße"  # ohne Padding
    assert lauf("Base64Codec", richtung="Decode", text="!!!").warnung


def test_csv_json_hin_und_zurueck():
    j = json.loads(lauf("CsvJson", richtung="CSV → JSON", text="name;alter\nAnna;30\nBen;25").text)
    assert j == [{"name": "Anna", "alter": "30"}, {"name": "Ben", "alter": "25"}]
    csv = lauf("CsvJson", richtung="JSON → CSV", text=json.dumps(j)).text
    assert csv.splitlines() == ["name,alter", "Anna,30", "Ben,25"]


def test_yaml_json():
    r = lauf("YamlJson", richtung="YAML → JSON", text="name: Argus\nfarben:\n  - amber\n  - gold\n")
    assert json.loads(r.text) == {"name": "Argus", "farben": ["amber", "gold"]}
    y = lauf("YamlJson", richtung="JSON → YAML", text='{"a": [1, 2]}').text
    assert y.strip() == "a:\n- 1\n- 2"


def test_zaehler():
    t = lauf("Zaehler", text="Hallo Welt\nzweite Zeile\n\nneuer Absatz").text
    assert "Wörter" in t and " 6" in t.split("Wörter")[1].splitlines()[0]
    assert "4" in t.split("Zeilen")[1].splitlines()[0]


def test_regex_tester():
    r = lauf("RegexTester", muster=r"(\d{4})-\d{2}", text="am 2026-11 und 2025-01")
    assert r.text.startswith("2 Treffer")
    assert "'2026'" in r.text
    assert "on #FFD873" in r.markup
    assert lauf("RegexTester", muster="(", text="x").warnung


def test_xml_pretty():
    t = lauf("XmlPretty", xml="<a><b x='1'>hi</b></a>").text
    assert t.splitlines()[-2].strip() == '<b x="1">hi</b>'
    assert lauf("XmlPretty", xml="<a><b></a>").warnung
    assert lauf("XmlPretty", xml='<!DOCTYPE x [<!ENTITY a "b">]><x>&a;</x>').warnung


def test_timestamp_finder():
    t = lauf("TimestampFinder", text="login 1700000000 dann 2026-11-28T10:00:00Z und 28.11.2026 14:30, ms 1700000000123").text
    assert "2023-11-14 22:13:20 UTC" in t
    assert "2026-11-28 10:00:00 UTC" in t
    assert "Deutsch" in t
    assert "Unix ms" in t
