import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from argus.core.tool import Feld, Tool

TRACKING = re.compile(
    r"^(utm_[a-z_]+|fbclid|gclid|gclsrc|dclid|gbraid|wbraid|msclkid|mc_cid|mc_eid|yclid|igshid|"
    r"_hsenc|_hsmi|mkt_tok|oly_anon_id|oly_enc_id|vero_id|wickedid|twclid|ttclid|li_fat_id|"
    r"s_cid|spm|si|ref_src|ref_url|ncid|cmpid|_ga|_gl|trk|trkCampaign|sc_campaign|epik)$", re.I)


def clean(url: str) -> tuple[str, list[str]]:
    teile = urlsplit(url.strip())
    weg, bleibt = [], []
    for k, v in parse_qsl(teile.query, keep_blank_values=True):
        (weg if TRACKING.match(k) else bleibt).append((k, v))
    return urlunsplit(teile._replace(query=urlencode(bleibt))), [k for k, _ in weg]


class UrlCleaner(Tool):
    name = "URL Cleaner"
    beschreibung = "Tracking-Parameter entfernen"
    hilfe = "Entfernt utm_*, fbclid, gclid, msclkid, igshid … Eine URL pro Zeile."
    kategorie, nr = "04", 14
    felder = [Feld("text", "URL(s)", art="mehrzeilig")]

    def run(self, e):
        out, entfernt = [], []
        for z in self.text(e, "text").splitlines():
            if not z.strip():
                continue
            neu, weg = clean(z)
            out.append(neu)
            entfernt += weg
        info = f"\n\nEntfernt: {', '.join(sorted(set(entfernt)))}" if entfernt else "\n\nKeine Tracking-Parameter gefunden."
        return "\n".join(out) + info
