from argus.modules.domains._dns import DnsTyp


def txt_text(roh: str) -> str:
    """'"v=spf1 " "include:x"' → 'v=spf1 include:x'"""
    teile = []
    for t in roh.split('" "'):
        teile.append(t.strip('"'))
    return "".join(teile)


def art(t: str) -> str:
    low = t.lower()
    if low.startswith("v=spf1"): return "SPF (wer darf Mails senden)"
    if low.startswith("v=dmarc1"): return "DMARC (Umgang mit gefälschten Mails)"
    if low.startswith("v=dkim1"): return "DKIM-Schlüssel"
    if "verification" in low or "verify" in low: return "Inhaber-Bestätigung"
    return ""


class TxtEintraege(DnsTyp):
    name = "TXT-Einträge"
    beschreibung = "SPF, DMARC und andere TXT-Einträge"
    hilfe = "Prüft zusätzlich _dmarc.<domain>."
    kategorie, nr = "03", 2
    typ = "TXT"

    def run(self, e):
        from argus.core import netz
        from argus.core.tool import ToolFehler

        d = netz.domain_pruefen(self.text(e, "domain"))
        eintraege = [txt_text(x) for x in netz.dns_abfrage(d, "TXT")]
        try:
            dmarc = [txt_text(x) for x in netz.dns_abfrage("_dmarc." + d, "TXT")]
        except ToolFehler:
            dmarc = []
        zeilen = []
        for t in eintraege:
            a = art(t)
            zeilen.append(f"• {t}" + (f"\n    → {a}" if a else ""))
        spf = any(t.lower().startswith("v=spf1") for t in eintraege)
        zeilen.append("")
        zeilen.append(f"SPF    {'vorhanden ✔' if spf else 'fehlt ✖'}")
        zeilen.append(f"DMARC  {dmarc[0] if dmarc else 'fehlt ✖'}")
        return f"{d}  ·  {len(eintraege)} TXT-Einträge\n\n" + "\n".join(zeilen)
