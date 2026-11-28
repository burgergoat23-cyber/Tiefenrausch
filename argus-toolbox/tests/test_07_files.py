import zipfile

import numpy as np
import pytest
from PIL import Image

from conftest import lauf


@pytest.fixture
def foto(tmp_path):
    """JPEG mit Kamera-Daten und GPS (Berlin, Brandenburger Tor)."""
    p = tmp_path / "urlaub.jpg"
    img = Image.new("RGB", (64, 48), (200, 120, 40))
    exif = Image.Exif()
    exif[271] = "Canon"
    exif[272] = "EOS 250D"
    exif[306] = "2026:07:14 15:30:00"
    gps = exif.get_ifd(0x8825)
    gps.update({1: "N", 2: (52.0, 30.0, 58.8), 3: "E", 4: (13.0, 22.0, 39.6)})
    img.save(p, exif=exif)
    return p


def test_exif(foto):
    r = lauf("ExifDaten", datei=f'"{foto}"')  # mit Anführungszeichen wie aus dem Explorer
    assert "Canon" in r.text and "EOS 250D" in r.text
    assert "GPS-POSITION     52.516333, 13.377667" in r.text
    assert "openstreetmap.org" in r.text and "GPS" in r.warnung


def test_exif_entfernen(foto):
    from argus.core.tool import ausfuehren
    from conftest import ALLE

    r = ausfuehren(ALLE["ExifDaten"](), {"datei": str(foto)}, "entfernen")
    kopie = foto.with_name("urlaub_ohne_metadaten.jpg")
    assert kopie.exists() and kopie.name in r.text
    assert not Image.open(kopie).getexif()
    assert "Keine EXIF-Metadaten" in lauf("ExifDaten", datei=str(kopie)).text
    assert Image.open(foto).getexif()[271] == "Canon"  # Original unverändert


def test_image_info(tmp_path):
    p = tmp_path / "bild.png"
    Image.new("RGBA", (1920, 1080)).save(p, dpi=(72, 72))
    t = lauf("ImageInfo", datei=str(p)).text
    assert "1920 × 1080" in t and "16:9" in t and "RGBA" in t and "Transparenz  ja" in t
    assert "kein lesbares Bild" in lauf("ImageInfo", datei=__file__).warnung


def test_file_hash(tmp_path):
    p = tmp_path / "abc.txt"
    p.write_bytes(b"abc")
    sha = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    t = lauf("FileHash", datei=str(p), vergleich=sha.upper()).text
    assert sha in t and "900150983cd24fb0d6963f7d28e17f72" in t and "STIMMT ✔ (SHA256)" in t
    assert "STIMMT NICHT" in lauf("FileHash", datei=str(p), vergleich="00ff").text
    assert "Nicht gefunden" in lauf("FileHash", datei=str(tmp_path / "fehlt.txt")).warnung


def test_zip_peek(tmp_path):
    p = tmp_path / "paket.zip"
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("readme.txt", "hallo " * 1000)
        z.writestr("ordner/rechnung.pdf.exe", b"MZ" + b"\0" * 100)
        z.writestr("../ausbruch.txt", "x")
    t = lauf("ZipPeek", datei=str(p)).text
    assert "3 Einträge" in t and "readme.txt" in t
    assert "Ausführbare Datei: ordner/rechnung.pdf.exe" in t and "Gefährlicher Pfad: ../ausbruch.txt" in t
    (tmp_path / "kein.zip").write_text("nein")
    assert "keine gültige ZIP" in lauf("ZipPeek", datei=str(tmp_path / "kein.zip")).warnung


def test_file_info_getarnt(tmp_path):
    p = tmp_path / "foto.jpg"
    p.write_bytes(b"MZ\x90\x00" + b"\0" * 60)
    r = lauf("FileInfo", datei=str(p))
    assert "Windows-Programm" in r.text and "getarntes Programm" in r.warnung
    q = tmp_path / "echt.png"
    Image.new("RGB", (2, 2)).save(q)
    r2 = lauf("FileInfo", datei=str(q))
    assert "PNG-Bild" in r2.text and r2.warnung is None


def test_file_compare(tmp_path):
    a, b, c = tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "c.txt"
    a.write_text("eins\nzwei\ndrei\n", encoding="utf-8")
    b.write_text("eins\nzwei\ndrei\n", encoding="utf-8")
    c.write_text("eins\nZWEI\ndrei\n", encoding="utf-8")
    assert "IDENTISCH" in lauf("FileCompare", a=str(a), b=str(b)).text
    r = lauf("FileCompare", a=str(a), b=str(c))
    assert "VERSCHIEDEN" in r.text and "+ZWEI" in r.text and "[green]+ZWEI[/]" in r.markup


def test_encoding_detect(tmp_path):
    p = tmp_path / "alt.txt"
    p.write_bytes("Größere Übungen für Bäcker – schöne Grüße aus München, äöüß.\r\n".encode("cp1252") * 5)
    t = lauf("EncodingDetect", datei=str(p)).text
    assert "Windows-1252" in t
    assert "Windows (CRLF)" in t
    q = tmp_path / "bom.txt"
    q.write_bytes(b"\xef\xbb\xbfhallo welt")
    assert "UTF-8 mit BOM" in lauf("EncodingDetect", datei=str(q)).text


def test_hex_dump(tmp_path):
    p = tmp_path / "x.bin"
    p.write_bytes(b"ARGUS\x00\x01\x02" + bytes(range(200)))
    t = lauf("HexDump", datei=str(p), anzahl="32").text
    assert "00000000  41 52 47 55 53 00 01 02  00 01 02 03" in t and "|ARGUS..." in t
    assert "00000010" in t and "00000020" not in t
    assert lauf("HexDump", datei=str(p), anzahl="5").warnung


def test_file_entropy(tmp_path):
    zufall, gleich = tmp_path / "z.bin", tmp_path / "g.bin"
    zufall.write_bytes(np.random.default_rng(1).integers(0, 256, 100_000, dtype=np.uint8).tobytes())
    gleich.write_bytes(b"A" * 10_000)
    assert "sehr hoch" in lauf("FileEntropy", datei=str(zufall)).text
    t = lauf("FileEntropy", datei=str(gleich)).text
    assert "0.000" in t and "niedrig" in t


def test_secret_scan(tmp_path):
    (tmp_path / "projekt").mkdir()
    (tmp_path / "projekt" / "config.py").write_text(
        'API_KEY = "AKIAIOSFODNN7EXAMPLE"\npassword = "SuperGeheim123"\ntoken = "xxxxxxxxxxxx"\n', encoding="utf-8")
    (tmp_path / "projekt" / ".env").write_text("GITHUB=ghp_" + "a1B2" * 9 + "\n", encoding="utf-8")
    (tmp_path / "projekt" / "node_modules").mkdir()
    (tmp_path / "projekt" / "node_modules" / "x.js").write_text('k="AKIAIOSFODNN7EXAMPLE"')
    (tmp_path / "projekt" / "bild.png").write_bytes(b"\x89PNG AKIAIOSFODNN7EXAMPLE")
    r = lauf("SecretScan", ordner=str(tmp_path / "projekt"))
    assert "3 Funde" in r.text, r.text
    assert "config.py:1  AWS Access Key  AKIAIO…PLE" in r.text
    assert "Passwort-Zuweisung" in r.text and "SuperGeheim123" not in r.text  # nur gekürzt
    assert "GitHub Token" in r.text and r.warnung
    sauber = tmp_path / "sauber"
    sauber.mkdir()
    (sauber / "a.py").write_text("print('hallo')")
    assert "Nichts gefunden" in lauf("SecretScan", ordner=str(sauber)).text


def _mini_pdf(pfad, text):
    inhalt = f"BT /F1 24 Tf 72 720 Td ({text}) Tj ET".encode()
    objekte = [b"<< /Type /Catalog /Pages 2 0 R >>",
               b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length " + str(len(inhalt)).encode() + b" >>stream\n" + inhalt + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               b"<< /Title (Testdokument) /Author (ARGUS) >>"]
    out, offs = bytearray(b"%PDF-1.4\n"), []
    for i, o in enumerate(objekte, 1):
        offs.append(len(out))
        out += f"{i} 0 obj\n".encode() + o + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objekte) + 1}\n0000000000 65535 f \n".encode()
    out += b"".join(f"{o:010d} 00000 n \n".encode() for o in offs)
    out += f"trailer\n<< /Size {len(objekte) + 1} /Root 1 0 R /Info 6 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    pfad.write_bytes(bytes(out))


def test_pdf_peek(tmp_path):
    p = tmp_path / "doc.pdf"
    _mini_pdf(p, "Hallo ARGUS PDF")
    t = lauf("PdfPeek", datei=str(p)).text
    assert "Seiten       1" in t and "Titel        Testdokument" in t and "Autor        ARGUS" in t
    assert "Hallo ARGUS PDF" in t and "210 × 297 mm" in t
    (tmp_path / "kaputt.pdf").write_bytes(b"%PDF-1.4 kaputt")
    assert lauf("PdfPeek", datei=str(tmp_path / "kaputt.pdf")).warnung


def test_qr_reader(tmp_path):
    import zxingcpp

    code = zxingcpp.create_barcode("https://example.com/argus", zxingcpp.BarcodeFormat.QRCode)
    bild = Image.fromarray(np.array(zxingcpp.write_barcode_to_image(code, scale=6)))
    p = tmp_path / "qr.png"
    bild.save(p)
    t = lauf("QrReader", datei=str(p)).text
    assert "1 Code(s)" in t and "https://example.com/argus" in t and "nicht automatisch geöffnet" in t
    leer = tmp_path / "leer.png"
    Image.new("RGB", (100, 100), "white").save(leer)
    assert "Kein QR-Code" in lauf("QrReader", datei=str(leer)).warnung


def _bild(p, muster, groesse=(256, 256)):
    """„Foto“ mit klaren Formen; Muster 1 und 7 sehen völlig verschieden aus."""
    from PIL import ImageDraw

    img = Image.new("RGB", (256, 256), (30, 60, 120) if muster == 1 else (230, 220, 200))
    d = ImageDraw.Draw(img)
    if muster == 1:
        d.ellipse((40, 40, 140, 140), fill=(250, 200, 40))
        d.rectangle((150, 120, 240, 240), fill=(20, 140, 60))
        d.polygon([(0, 256), (128, 160), (256, 256)], fill=(90, 70, 50))
    else:
        for i in range(0, 256, 32):
            d.rectangle((i, 0, i + 15, 256), fill=(20, 20, 20))
        d.ellipse((150, 20, 230, 100), fill=(200, 30, 30))
    img.resize(groesse, Image.LANCZOS).save(p)


def test_similar_images(tmp_path):
    _bild(tmp_path / "original.png", 1)
    _bild(tmp_path / "klein.jpg", 1, (96, 96))
    _bild(tmp_path / "anders.png", 7)
    t = lauf("SimilarImages", ordner=str(tmp_path), schwelle="6").text
    assert "3 Bilder geprüft, 1 Gruppen" in t
    gruppe = t.split("Gruppe 1")[1]
    assert "original.png" in gruppe and "klein.jpg" in gruppe and "anders.png" not in gruppe


def test_duplicate_finder(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "foto.jpg").write_bytes(b"x" * 5000)
    (tmp_path / "foto_kopie.jpg").write_bytes(b"x" * 5000)
    (tmp_path / "gleich_gross.jpg").write_bytes(b"y" * 5000)
    (tmp_path / "leer1.txt").write_bytes(b"")
    (tmp_path / "leer2.txt").write_bytes(b"")
    t = lauf("DuplicateFinder", ordner=str(tmp_path)).text
    assert "5 Dateien geprüft, 1 Gruppen" in t and "Unnötig belegt: 4,9 KB" in t
    assert "a/foto.jpg" in t.replace("\\", "/") and "foto_kopie.jpg" in t and "gleich_gross" not in t
    assert "kein Ordner" in lauf("DuplicateFinder", ordner=__file__).warnung


def test_eigener_phash_wie_imagehash(tmp_path):
    """Unser numpy-pHash liefert dieselben Bits wie die Bibliothek imagehash (falls installiert)."""
    imagehash = pytest.importorskip("imagehash")
    from argus.core.bildhash import phash

    for muster in (1, 7):
        p = tmp_path / f"b{muster}.png"
        _bild(p, muster)
        with Image.open(p) as b:
            assert (phash(b) == imagehash.phash(b).hash.flatten()).all()


def test_pfad_anzeige_mit_tilde(tmp_path, monkeypatch):
    from pathlib import Path

    from argus.core.dateien import anzeige

    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    (tmp_path / "Bilder").mkdir()
    assert anzeige(tmp_path / "Bilder").replace("\\", "/") == "~/Bilder"
    assert anzeige(Path("/etc")) == "/etc"
