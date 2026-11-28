"""Eigene Ordner nach versehentlich gespeicherten Schlüsseln durchsuchen."""
import re

from argus.core import dateien
from argus.core.tool import Ergebnis
from argus.modules.files._basis import ORDNER, DateiTool

MUSTER = [
    ("AWS Access Key", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GitHub Token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("GitHub Fine-grained Token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{60,}\b")),
    ("GitLab Token", re.compile(r"\bglpat-[A-Za-z0-9_-]{20,}\b")),
    ("Slack Token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("Stripe Secret Key", re.compile(r"\b[sr]k_live_[A-Za-z0-9]{20,}\b")),
    ("Google API Key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("OpenAI API Key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}\b")),
    ("Anthropic API Key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{32,}\b")),
    ("Discord Bot Token", re.compile(r"\b[MNO][A-Za-z0-9_-]{23,25}\.[A-Za-z0-9_-]{6}\.[A-Za-z0-9_-]{27,38}\b")),
    ("Discord Webhook", re.compile(r"https://(?:ptb\.|canary\.)?discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9_-]+")),
    ("Privater Schlüssel", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY")),
    ("JSON Web Token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")),
    ("Passwort in Zugangs-URL", re.compile(r"[a-z][a-z0-9+.-]*://[^\s:/@]+:[^\s:/@]{3,}@[^\s/]+", re.I)),
    ("Passwort-Zuweisung", re.compile(r"(?i)\b(pass(?:word|wort)?|pwd|secret|api[_-]?key|token)\s*[:=]\s*[\"']([^\"'\s]{8,})[\"']")),
]
TEXT_ENDUNGEN = {".py", ".js", ".ts", ".jsx", ".tsx", ".json", ".env", ".yml", ".yaml", ".toml", ".ini", ".cfg",
                 ".conf", ".txt", ".md", ".sh", ".bat", ".ps1", ".php", ".rb", ".go", ".java", ".kt", ".cs",
                 ".cpp", ".c", ".h", ".html", ".xml", ".properties", ".gradle", ".tf", ".lua", ".rs", ".swift", ""}


def maskiere(s: str) -> str:
    return s[:6] + "…" + s[-3:] if len(s) > 12 else s[:2] + "…"


def scanne_text(text: str):
    for nr, zeile in enumerate(text.splitlines(), 1):
        if len(zeile) > 2000:
            zeile = zeile[:2000]
        gesehen = []
        for art, rx in MUSTER:
            for m in rx.finditer(zeile):
                wert = m.group(2) if art == "Passwort-Zuweisung" else m.group(0)
                if any(wert in g or g in wert for g in gesehen):
                    continue  # schon von einem genaueren Muster gefunden
                gesehen.append(wert)
                if art == "Passwort-Zuweisung" and re.fullmatch(r"(x+|\*+|<.*>|\$\{.*\}|changeme|password|dein.*)", wert, re.I):
                    continue
                yield nr, art, maskiere(wert)


class SecretScan(DateiTool):
    name = "Secret Scan"
    beschreibung = "Ordner nach versehentlichen API-Keys durchsuchen"
    hilfe = ("Vor dem Hochladen (z. B. auf GitHub) prüfen, ob Passwörter oder Tokens im Code stehen. "
             "Treffer werden nur gekürzt angezeigt und nirgends gespeichert.")
    nr = 10
    felder = [ORDNER]

    def run(self, e):
        ordner = dateien.pfad(self.text(e, "ordner"), ordner=True)
        treffer, geprueft = [], 0
        for p in dateien.dateien_in(ordner):
            if p.suffix.lower() not in TEXT_ENDUNGEN and not p.name.startswith(".env"):
                continue
            if p.stat().st_size > 2_000_000:
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            geprueft += 1
            for nr, art, wert in scanne_text(text):
                treffer.append(f"{p.relative_to(ordner)}:{nr}  {art}  {wert}")
        kopf = f"{dateien.anzeige(ordner)}\n{geprueft} Textdateien geprüft, {len(treffer)} Funde"
        if not treffer:
            return kopf + "\n\nNichts gefunden ✔"
        return Ergebnis(kopf + "\n\n" + "\n".join(treffer[:500]),
                        warnung="Mögliche Geheimnisse gefunden – vor dem Hochladen entfernen und den Schlüssel erneuern!")
