"""Eingefügte E-Mail-Header lesen: Absender, Weg der Mail, SPF/DKIM/DMARC."""
import re
from email import policy
from email.parser import HeaderParser

from argus.core.tool import Feld, Tool, ToolFehler

IP_RE = re.compile(r"\[?((?:\d{1,3}\.){3}\d{1,3}|[0-9a-fA-F]*:[0-9a-fA-F:]+)\]?")


def received_lesen(wert: str) -> dict:
    w = " ".join(wert.split())
    von = re.search(r"from\s+(\S+)(?:\s+\(([^)]*)\))?", w, re.I)
    durch = re.search(r"by\s+(\S+)", w, re.I)
    datum = w.rsplit(";", 1)[1].strip() if ";" in w else ""
    ip = None
    if von and von.group(2):
        m = IP_RE.search(von.group(2))
        ip = m.group(1) if m else None
    return {"von": von.group(1) if von else "?", "ip": ip, "durch": durch.group(1) if durch else "?", "zeit": datum}


def basis(domain: str) -> str:
    """mail.paypal.com → paypal.com (grob: die letzten zwei Teile)."""
    return ".".join(domain.lower().rstrip(".>").split(".")[-2:])


def auth_lesen(werte: list[str]) -> dict:
    erg = {}
    for w in werte:
        for art in ("spf", "dkim", "dmarc"):
            m = re.search(rf"\b{art}=(\w+)", w, re.I)
            if m and art not in erg:
                erg[art] = m.group(1).lower()
    return erg


class EmailHeaders(Tool):
    name = "Email Headers"
    beschreibung = "Absender-Server, Weg der Mail, SPF/DKIM"
    hilfe = ("Im Mailprogramm „Original anzeigen“ / „Quelltext“ wählen und die Kopfzeilen hier einfügen. "
             "Hilft, gefälschte Mails (Phishing) zu erkennen.")
    kategorie, nr, vip = "06", 6, True
    felder = [Feld("header", "E-Mail-Header", art="mehrzeilig")]

    def run(self, e):
        roh = self.text(e, "header").replace("\r\n", "\n").lstrip()
        msg = HeaderParser(policy=policy.default).parsestr(roh)
        if not msg.keys():
            raise ToolFehler("Keine Header erkannt. Es müssen Zeilen wie „From: …“ oder „Received: …“ sein.")
        zeilen = ["ABSENDER"]
        for k in ("From", "Reply-To", "Return-Path", "Sender", "To", "Subject", "Date", "Message-ID"):
            if msg.get(k):
                zeilen.append(f"  {k:<12} {msg.get(k)}")
        warnungen = []
        frm = re.search(r"@([\w.-]+)", str(msg.get("From", "")))
        rp = re.search(r"@([\w.-]+)", str(msg.get("Return-Path", "")))
        rt = re.search(r"@([\w.-]+)", str(msg.get("Reply-To", "")))
        if frm and rp and basis(rp.group(1)) != basis(frm.group(1)):
            warnungen.append(f"Return-Path ({rp.group(1)}) passt nicht zur Absender-Domain ({frm.group(1)}).")
        if frm and rt and basis(rt.group(1)) != basis(frm.group(1)):
            warnungen.append(f"Antworten gehen an eine andere Domain ({rt.group(1)}).")
        stationen = [received_lesen(str(w)) for w in (msg.get_all("Received") or [])]
        zeilen.append(f"\nWEG DER MAIL ({len(stationen)} Stationen, vom Absender zu dir)")
        for i, s in enumerate(reversed(stationen), 1):
            ip = f" [{s['ip']}]" if s["ip"] else ""
            von = f"{s['von']}{ip} → " if s["von"] != "?" else "intern → "
            zeilen.append(f"  {i}. {von}{s['durch']}")
            if s["zeit"]:
                zeilen.append(f"     {s['zeit']}")
        if stationen and stationen[-1]["ip"]:
            zeilen.append(f"\n  Erster Server (Absender): {stationen[-1]['von']} [{stationen[-1]['ip']}]")
        auth = auth_lesen([str(w) for w in (msg.get_all("Authentication-Results") or []) + (msg.get_all("Received-SPF") or [])])
        if msg.get("Received-SPF") and "spf" not in auth:
            auth["spf"] = str(msg.get("Received-SPF")).split()[0].lower()
        zeilen.append("\nPRÜFUNGEN")
        for art in ("spf", "dkim", "dmarc"):
            wert = auth.get(art, "nicht angegeben")
            zeichen = "✔" if wert == "pass" else "✖" if wert in ("fail", "softfail", "permerror") else "?"
            zeilen.append(f"  {art.upper():<6} {zeichen} {wert}")
            if wert in ("fail", "softfail"):
                warnungen.append(f"{art.upper()} ist fehlgeschlagen – der Absender könnte gefälscht sein.")
        if warnungen:
            zeilen.append("\nACHTUNG")
            zeilen += [f"  ⚠ {w}" for w in warnungen]
        return "\n".join(zeilen)
