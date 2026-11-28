import re
import uuid

from conftest import lauf


def test_umwandeln():
    assert lauf("Umwandeln", art="ROT13", text="Hallo").text == "Unyyb"
    assert lauf("Umwandeln", art="Text → Hex", text="A").text == "41"
    assert lauf("Umwandeln", art="Hex → Text", text="41 42").text == "AB"
    assert lauf("Umwandeln", art="URL kodieren", text="a b").text == "a%20b"


def test_encoding():
    for v in ("Base32", "Base64", "Base85", "Ascii85"):
        enc = lauf("Encoding", verfahren=v, richtung="Encode", text="Argus ✓").text
        assert lauf("Encoding", verfahren=v, richtung="Decode", text=enc).text == "Argus ✓"
    assert lauf("Encoding", verfahren="Base32", richtung="Encode", text="hi").text == "NBUQ===="


def test_uuid_gen():
    zeilen = lauf("UuidGen", anzahl="3").text.splitlines()
    assert len(zeilen) == 3 and all(uuid.UUID(z).version == 4 for z in zeilen)
    assert lauf("UuidGen", anzahl="0").warnung


def test_hash_text():
    t = lauf("HashText", text="abc").text
    assert "900150983cd24fb0d6963f7d28e17f72" in t
    assert "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad" in t


def test_passwort_gen():
    t = lauf("PasswortGen", laenge="16", anzahl="4", sonder=True).text
    pw = t.split("\n\n")[0].splitlines()
    assert len(pw) == 4 and all(len(p) == 16 for p in pw)
    assert all(re.search(r"[a-z]", p) and re.search(r"[A-Z]", p) and re.search(r"\d", p) for p in pw)
    assert lauf("PasswortGen", laenge="4").warnung


def test_passwort_staerke():
    schwach = lauf("PasswortStaerke", pw="passwort123").text
    stark = lauf("PasswortStaerke", pw="k7#Vq!m2Lz@9wPx4&Rt").text
    assert "sehr schwach" in schwach
    assert "sehr stark" in stark


def test_passwort_staerke_typische_muster():
    """Wort + Jahreszahl + Sonderzeichen ist schwach – egal wo das Sonderzeichen steht."""
    for pw in ("Sommer2024!", "!Sommer2024", "S0mm3r2024", "Fussball1998?", "qwertz2023!"):
        t = lauf("PasswortStaerke", pw=pw).text
        assert "Stärke: schwach" in t or "sehr schwach" in t, (pw, t)
    t = lauf("PasswortStaerke", pw="Sommer2024!").text
    assert "bekanntes Wort" in t and "Jahreszahl" in t
    # zufällige lange Passphrase bleibt stark
    assert "stark" in lauf("PasswortStaerke", pw="Kx9!vR2#pQ7&mW4z").text


def test_time_convert():
    t = lauf("TimeConvert", zeit="1700000000").text
    assert "2023-11-14 22:13:20 UTC" in t and "Unix (ms)    1700000000000" in t
    assert "2023-11-14T22:13:20Z" in lauf("TimeConvert", zeit="2023-11-14T22:13:20Z").text
    assert lauf("TimeConvert", zeit="quatsch").warnung


def test_dedupe():
    t = lauf("Dedupe", text="a\nb\nA\na \nc", ignorecase=True).text
    assert t.startswith("a\nb\nc") and "2 entfernt" in t


def test_unicode_peek():
    t = lauf("UnicodePeek", text="A\u200b€").text
    assert "U+0041" in t and "LATIN CAPITAL LETTER A" in t
    assert "U+200B" in t and "unsichtbar" in t
    assert "EURO SIGN" in t


def test_token_maker():
    hexe = lauf("TokenMaker", art="Hex", bytes="16", anzahl="2").text.splitlines()
    assert len(hexe) == 2 and all(re.fullmatch(r"[0-9a-f]{32}", h) for h in hexe)
    pin = lauf("TokenMaker", art="Zahlen (PIN)", bytes="6", anzahl="1").text
    assert re.fullmatch(r"\d{6}", pin)


def test_text_compare():
    r = lauf("TextCompare", a="eins\nzwei\ndrei", b="eins\nZWEI\ndrei\nvier")
    assert r.text.startswith("+2 Zeilen neu, −1 Zeilen weg")
    assert "[green]+ZWEI[/]" in r.markup
    assert lauf("TextCompare", a="x", b="x").text == "Die Texte sind gleich."


def test_url_defang():
    assert lauf("UrlDefang", text="https://x.com/a.html").text == "hxxps://x[.]com/a[.]html"
    assert lauf("UrlDefang", text="1.2.3.4").text == "1[.]2[.]3[.]4"


def test_url_refang():
    assert lauf("UrlRefang", text="hxxps://x[.]com").text == "https://x.com"
    assert lauf("UrlRefang", text="info[at]x[.]de").text == "info@x.de"


def test_url_cleaner():
    t = lauf("UrlCleaner", text="https://shop.de/p?id=5&utm_source=nl&fbclid=abc&farbe=rot#top").text
    assert t.splitlines()[0] == "https://shop.de/p?id=5&farbe=rot#top"
    assert "fbclid" in t and "utm_source" in t
