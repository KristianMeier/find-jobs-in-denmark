#!/usr/bin/env python3
"""Lav et CV til tekst, og mål de signaler, der afgør om det er et IT-CV.

Scriptet afgør ikke noget selv ud over IT-spørgsmålet. Søgeordene udledes af
modellen, der læser teksten, fordi det kræver forståelse af, hvad en titel
betyder. IT-testen er derimod ren optælling, og den skal være ren optælling:
en afgørelse, der kan efterprøves, er bedre end en, der lyder rigtig.

Reglerne står i references/cv-til-profil.md. Ændres de her, skal de ændres der.

Brug:
    python3 cv_tekst.py mit-cv.docx --out cv.md
    python3 cv_tekst.py mit-cv.pdf --json

Formater: .docx, .pdf, .md, .txt. En skannet pdf giver ingen tekst; det siger
scriptet i stedet for at gætte.

Exit 0 ved tekst ud, 1 når filen ikke kunne læses eller var tom.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
import zipfile
from pathlib import Path

# ------------------------------------------------------------------ IT-signaler
# Liste A: en titel, en arbejdsgiver har skrevet. Stærkeste signal.
TITEL_IT = [
    "udvikler", "developer", "programmør", "programmer", "software engineer",
    "software architect", "systemudvikler", "frontend", "front-end", "backend",
    "back-end", "fullstack", "full stack", "full-stack", "devops", "sre",
    "data engineer", "machine learning", "ml engineer", "ai engineer",
    "it-arkitekt", "it arkitekt", "solution architect", "tech lead",
    "platform engineer", "embedded", "software udvikler", "softwareudvikler",
]

# Liste B: værktøjer, kun en person, der bygger software, har.
VAERKTOEJ_IT = [
    "python", "java", "c#", "typescript", "javascript", "golang", "rust",
    "kotlin", "swift", "scala", "php", "ruby", "c++", "objective-c", "dart",
    "elixir", "react", "vue", "angular", "svelte", ".net", "dotnet", "spring",
    "django", "flask", "node", "express", "rails", "laravel", "fastapi",
    "git", "github", "gitlab", "docker", "kubernetes", "terraform", "ansible",
    "jenkins", "ci/cd", "github actions", "helm", "grafana", "prometheus",
]

# Liste C: forretningsværktøjer. Gør ALDRIG et CV til et IT-CV. En disponent,
# en controller og en indkøber har dem alle, og tælles de med, bliver halvdelen
# af alle danske CVer et IT-CV.
VAERKTOEJ_GRAENSE = [
    "sap", "erp", "excel", "power bi", "powerbi", "tableau", "qlik",
    "salesforce", "dynamics", "sharepoint", "jira", "confluence", "office",
    "navision", "business central", "wms", "tms", "sql", "access", "vba",
]


def _ord_i(tekst: str, ord_: str) -> bool:
    """Helt ord, ikke en stump. 'java' må ikke ramme 'javascript'."""
    m = re.escape(ord_)
    # Ord med tegn, som \b ikke virker omkring: c#, c++, .net, ci/cd
    if re.search(r"[^\w\s]", ord_):
        return re.search(rf"(?<![\w]){m}(?![\w])", tekst) is not None
    return re.search(rf"\b{m}\b", tekst) is not None


def it_signaler(tekst: str) -> dict:
    """Tæl signalerne. Afgørelsen er ja, nej eller usikker."""
    t = tekst.lower()
    # java må ikke tælles, fordi javascript står der
    titler = [o for o in TITEL_IT if _ord_i(t, o)]
    vaerkt = sorted({o for o in VAERKTOEJ_IT if _ord_i(t, o)})
    graense = sorted({o for o in VAERKTOEJ_GRAENSE if _ord_i(t, o)})

    if titler:
        svar, hvorfor = "ja", f"signal A, titlen siger: {', '.join(titler[:3])}"
    elif len(vaerkt) >= 3:
        svar, hvorfor = "ja", f"signal B, {len(vaerkt)} udviklingsværktøjer: {', '.join(vaerkt[:5])}"
    elif vaerkt:
        svar, hvorfor = "usikker", f"signal B, kun {len(vaerkt)}: {', '.join(vaerkt)}"
    elif len(graense) >= 2:
        svar, hvorfor = "nej", f"ingen IT-titel, ingen udviklingsværktøjer, {len(graense)} grænseværktøjer: {', '.join(graense[:5])}"
    else:
        svar, hvorfor = "nej", "ingen IT-titel og ingen udviklingsværktøjer"

    return {
        "er_it": svar,
        "hvorfor": hvorfor,
        "titler_fundet": titler,
        "udviklingsvaerktoej": vaerkt,
        "graensevaerktoej": graense,
        "portaler": (
            ["jobnet", "jobindex", "linkedin", "it-jobbank", "thehub"]
            if svar == "ja"
            else ["jobnet", "jobindex", "linkedin"]
        ),
    }


# ----------------------------------------------------------------- filformater


def _docx(sti: Path) -> str:
    """Tekst ud af en .docx uden afhængigheder."""
    with zipfile.ZipFile(sti) as z:
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    # afsnit for afsnit, så linjeskift bevares
    afsnit = re.split(r"</w:p>", xml)
    ud = []
    for a in afsnit:
        dele = re.findall(r"<w:t[^>]*>(.*?)</w:t>", a, re.S)
        if dele:
            linje = "".join(dele)
            linje = (
                linje.replace("&amp;", "&")
                .replace("&lt;", "<")
                .replace("&gt;", ">")
                .replace("&quot;", '"')
                .replace("&apos;", "'")
            )
            ud.append(linje)
    return "\n".join(ud)


def _pdf(sti: Path) -> str:
    """pdftotext hvis den er der, ellers pypdf. Begge kan mangle."""
    import shutil
    import subprocess

    if shutil.which("pdftotext"):
        r = subprocess.run(
            ["pdftotext", "-layout", str(sti), "-"],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except ImportError:
            raise RuntimeError(
                "pdf kræver pdftotext (poppler) eller pypdf. "
                "Installer en af dem, eller gem CVet som docx."
            )
    return "\n".join((s.extract_text() or "") for s in PdfReader(str(sti)).pages)


def laes(sti: Path) -> str:
    e = sti.suffix.lower()
    if e == ".docx":
        t = _docx(sti)
    elif e == ".pdf":
        t = _pdf(sti)
    elif e in (".md", ".txt", ".markdown", ".text", ""):
        t = sti.read_text(encoding="utf-8", errors="replace")
    else:
        raise RuntimeError(f"ukendt format {e}. Brug docx, pdf, md eller txt.")
    t = unicodedata.normalize("NFC", t)
    t = re.sub(r"[ \t]+\n", "\n", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def main() -> int:
    p = argparse.ArgumentParser(description="CV til tekst, plus IT-signalerne.")
    p.add_argument("cv", help="CV-filen: docx, pdf, md eller txt")
    p.add_argument("--out", help="skriv teksten hertil, ellers stdout")
    p.add_argument("--json", action="store_true", help="kun signalerne, som JSON")
    a = p.parse_args()

    sti = Path(a.cv)
    if not sti.is_file():
        print(f"cv_tekst: findes ikke: {sti}", file=sys.stderr)
        return 1
    try:
        tekst = laes(sti)
    except Exception as e:  # noqa: BLE001
        print(f"cv_tekst: {e}", file=sys.stderr)
        return 1

    if len(tekst) < 200:
        print(
            f"cv_tekst: kun {len(tekst)} tegn ud af {sti.name}. "
            "Filen er sandsynligvis skannet eller et billede. "
            "Bed om CVet som docx eller en pdf med tekstlag. Gæt ikke indholdet.",
            file=sys.stderr,
        )
        return 1

    sig = it_signaler(tekst)
    sig["tegn"] = len(tekst)
    sig["fil"] = sti.name

    if a.json:
        print(json.dumps(sig, ensure_ascii=False, indent=2))
        return 0

    if a.out:
        Path(a.out).write_text(tekst, encoding="utf-8")
        print(f"cv_tekst: {len(tekst)} tegn -> {a.out}", file=sys.stderr)
    else:
        sys.stdout.write(tekst)
    print(
        f"cv_tekst: er_it={sig['er_it']} ({sig['hvorfor']})\n"
        f"cv_tekst: portaler={', '.join(sig['portaler'])}",
        file=sys.stderr,
    )
    if sig["er_it"] == "usikker":
        print(
            "cv_tekst: stil ét spørgsmål, se references/cv-til-profil.md afsnit D.",
            file=sys.stderr,
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
