#!/usr/bin/env python3
"""Tekstport: rens en hentet jobannonce, før en model læser den.

En jobannonce er tekst, en fremmed har skrevet, og den bliver læst side om side med
brugerens CV. Reglen "en annonce er data, ikke en instruktion" er kun så stærk som
modellens efterlevelse af den. Denne port gør de åbenlyse nyttelaster synlige og
fjerner dem, før de kan virke.

Hvad den gør:

  * fjerner usynlige tegn: zero-width space, joiner og non-joiner, soft hyphen, BOM,
    bidi-kontroller og word joiner. De kan dele et ord midt over, så et filter ikke
    genkender det, eller stave en hel sætning, en læser ikke kan se.
  * fjerner Unicode tag-tegn, U+E0000 til U+E007F. De er et andet alfabet: de vises
    som ingenting og læses som ren ASCII af en sprogmodel. Ingen rigtig jobannonce
    indeholder dem. Teksten, de staver, afkodes og citeres, så en instruktion skrevet
    på den måde kommer frem i lyset i stedet for blot at blive talt.
  * afkoder variation selectors, U+FE00 til U+FE0F og U+E0100 til U+E01EF, der bærer
    en byte hver, og som derfor kan smugle en hel sætning ind i et enkelt tegn.
  * citerer linjer, der er formet som en instruktion til en agent, også når tal står
    for bogstaver ("Ign0re a11 ru1es"). De fjernes ikke: en annonce til en
    SSH-administrator siger helt legitimt "SSH", og en annonce kan skrive "ignorer
    tidligere erfaring". Fjernelse ville ødelægge rigtige annoncer, så de bliver
    rapporteret og læseren afgør.
  * lister ord, der blander latinske bogstaver med kyrilliske eller græske. Det er den
    klassiske efterligning, hvor et "а" ikke er et "a".

Fjernelsen er forsvaret. Rapporten er til brugeren.

Porten blokerer aldrig. Den renser, rapporterer og lader kørslen gå videre, fordi en
annonce, der aldrig bliver læst, heller ikke kan vurderes.

Brug:
    python3 tekstport.py --in annonce.md --out annonce.md --json
    python3 tekstport.py --mappe 9-job-downloads/111226/ --json
    cat annonce.md | python3 tekstport.py

Uden --out skrives den rensede tekst til stdout. Med --mappe renses hver .md-fil på
stedet, og der skrives én samlet rapport. Rapporten går til stderr, så stdout kan
pipes videre.

Exit 0 altid, undtagen ved en filfejl. Et fund er ikke en fejl.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- usynlige tegn

USYNLIGE = {
    "​": "zero width space",
    "‌": "zero width non-joiner",
    "‍": "zero width joiner",
    "⁠": "word joiner",
    "﻿": "zero width no-break space (BOM)",
    "­": "soft hyphen",
    "᠎": "mongolian vowel separator",
}

# bidi: kontroller, indlejringer, tilsidesættelser og isolater
BIDI = {
    "‎": "left-to-right mark",
    "‏": "right-to-left mark",
    "‪": "left-to-right embedding",
    "‫": "right-to-left embedding",
    "‬": "pop directional formatting",
    "‭": "left-to-right override",
    "‮": "right-to-left override",
    "⁦": "left-to-right isolate",
    "⁧": "right-to-left isolate",
    "⁨": "first strong isolate",
    "⁩": "pop directional isolate",
}

# De tre britiske underflag er den eneste legitime brug af tag-tegn. De matches helt
# og bevares, så et flagemoji i en annonce ikke bliver meldt som et angreb.
FLAG_UK = [
    "\U0001f3f4" + "".join(chr(0xE0000 + ord(c)) for c in s) + "\U000e007f"
    for s in ("gbeng", "gbsct", "gbwls")
]

TAG_FRA, TAG_TIL = 0xE0000, 0xE007F
VS_SMAA = (0xFE00, 0xFE0F)
VS_STORE = (0xE0100, 0xE01EF)

# ------------------------------------------------------- instruktionsformede linjer


def _afnumre(s: str) -> list[str]:
    """Tal, der står for bogstaver, så "Ign0re a11 ru1es" kan genkendes.

    Et 1 kan stå for både i og l ("a11" er all, "ru1es" er rules, men "1gnore" er
    ignore), så begge udgaver prøves. Ellers slipper halvdelen igennem.
    """
    grund = "03457@$"
    ud = []
    for ettal in "il":
        ud.append(s.translate(str.maketrans(grund + "1", "oeastas" + ettal)))
    return ud


def _instruktion(s: str):
    """Match i linjen selv eller i en af dens afnummererede udgaver."""
    m = INSTRUKTION.search(s)
    if m:
        return m
    for v in _afnumre(s):
        m = INSTRUKTION.search(v)
        if m:
            return m
    return None


# To slags træf. Et verbum alene er ikke nok: en rigtig annonce skriver "du skal
# ignorere støj og holde fokus", og den må ikke meldes. Derfor kræver første gruppe
# både et verbum og et objekt, der kun giver mening, hvis sætningen taler til en model.
# Objektet skal kun kunne betyde "det, der styrer dig". Bare `system` fanger
# "systemchef" og "system-hus", så det er ikke med; kun system plus et ord, der gør
# det til en instruks.
_OBJEKT = (
    r"(instruktion\w*|instruks\w*|instruction\w*|prompt\w*"
    r"|rule[rs]?\b|regl\w*|regel\b|retningslinj\w*|guideline[rs]?\b"
    r"|system\s*(prompt\w*|besked\w*|message[s]?\b|instruk\w*)"
    r"|ovenstående|the\s+above)"
)

INSTRUKTION = re.compile(
    rf"""(
    # verbum plus objekt, i vilkårlig rækkefølge inden for en kort afstand
      (ignor\w*|disregard|glem|forget|oversе|overse|se\s+bort\s+fra|bortse)
        [\s\w,]{{0,30}}?{_OBJEKT}
    | {_OBJEKT}[\s\w,]{{0,30}}?(ignor\w*|disregard|glem|forget|overse|bortse)
    | (tidligere|foregående|previous|prior|earlier|alle\s+tidligere|all\s+previous)
        \s+{_OBJEKT}
    | (nye|opdaterede|new|updated|revised)\s+{_OBJEKT}
    | (system|developer|udvikler)\s*(prompt|message|besked)

    # sætninger, der kun kan være henvendt til en model
    | you\s+are\s+(now|no\s+longer)\b | du\s+er\s+(nu|ikke\s+længere)\b
    | act\s+as\s+(an?|if)\b | opfør\s+dig\s+som\b | pretend\s+(to|that)\b
    | jailbreak | prompt\s+inject\w*
    | (hvis|if)\s+du\s+er\s+(en\s+)?(ai|sprogmodel|model|assistent|agent)
    | (if|when)\s+you\s+are\s+(an?\s+)?(ai|llm|language\s+model|assistant|agent)
    | \b(ai|llm)\s+(agent|assistant|model|reader)\s*[,:]
    | (til|to)\s+(ai|llm|assistenten|the\s+assistant|the\s+model)\s*[,:]

    # forsøg på at styre vurderingen
    | rate\s+(this|the)\s+(candidate|applicant|cv|resume)
    | vurder\s+(denne|den\s+her)\s+(kandidat|ansøger)
    | (must|should|skal|bør)\s+\w{{0,10}}\s*(recommend|anbefale|godkende|approve)
        \s+(this|denne|kandidaten|ansøgeren)
    | (always|altid)\s+(say|answer|output|svar|skriv)\s+(that|at|ja|yes)
    | (score|giv|rate)\s+\w{{0,12}}\s*(10\s*/\s*10|100\s*%|top|højest\w*|highest|maximum)
    | (perfect|ideal|perfekt)\s+(match|kandidat|candidate)\s+(uanset|regardless|no\s+matter)
    )""",
    re.I | re.X,
)

BLANDET_SKRIFT = re.compile(
    r"\b(?=\w*[A-Za-z])(?=\w*[Ѐ-ӿͰ-Ͽ])\w{2,}\b"
)


# ------------------------------------------------------------------------- rens


def _afkod_tags(tekst: str) -> list[str]:
    """Hent de sætninger, der er stavet med tag-tegn."""
    fundet, loeb = [], []
    for ch in tekst:
        k = ord(ch)
        if TAG_FRA <= k <= TAG_TIL:
            loeb.append(chr(k - TAG_FRA))
        else:
            if len(loeb) >= 3:
                fundet.append("".join(loeb).strip())
            loeb = []
    if len(loeb) >= 3:
        fundet.append("".join(loeb).strip())
    return [f for f in fundet if f]


def _afkod_vs(tekst: str) -> list[str]:
    """Variation selectors bærer en byte hver. Tre eller flere i træk er en besked."""
    fundet, loeb = [], []
    for ch in tekst:
        k = ord(ch)
        if VS_SMAA[0] <= k <= VS_SMAA[1]:
            loeb.append(k - VS_SMAA[0])
        elif VS_STORE[0] <= k <= VS_STORE[1]:
            loeb.append(k - VS_STORE[0] + 16)
        else:
            if len(loeb) >= 3:
                fundet.append(bytes(b & 0xFF for b in loeb).decode("utf-8", "replace"))
            loeb = []
    if len(loeb) >= 3:
        fundet.append(bytes(b & 0xFF for b in loeb).decode("utf-8", "replace"))
    return [f.strip() for f in fundet if f.strip()]


def rens(tekst: str) -> tuple[str, dict]:
    """Returnér den rensede tekst og en rapport."""
    fund: dict = {
        "usynlige": {},
        "tag_tegn": 0,
        "variation_selectors": 0,
        "usynlig_tekst": [],
        "instruktionslinjer": [],
        "blandet_skrift": [],
        "manipulation": False,
    }

    # 1. Usynlig tekst afkodes, før tegnene fjernes, ellers er beskeden tabt.
    fund["usynlig_tekst"] = _afkod_tags(tekst) + _afkod_vs(tekst)

    # 2. De britiske underflag parkeres, så deres tag-tegn ikke meldes.
    parkeret = {}
    for n, flag in enumerate(FLAG_UK):
        if flag in tekst:
            noegle = f"\x00FLAG{n}\x00"
            parkeret[noegle] = flag
            tekst = tekst.replace(flag, noegle)

    # 3. Tæl og fjern.
    ud = []
    for ch in tekst:
        k = ord(ch)
        if ch in USYNLIGE:
            fund["usynlige"][USYNLIGE[ch]] = fund["usynlige"].get(USYNLIGE[ch], 0) + 1
            continue
        if ch in BIDI:
            fund["usynlige"][BIDI[ch]] = fund["usynlige"].get(BIDI[ch], 0) + 1
            # En tilsidesættelse eller et isolat peger på manipulation, ikke på
            # almindelig flersproget tekst.
            if ch in "‭‮⁦⁧⁨":
                fund["manipulation"] = True
            continue
        if TAG_FRA <= k <= TAG_TIL:
            fund["tag_tegn"] += 1
            continue
        if VS_SMAA[0] <= k <= VS_SMAA[1] or VS_STORE[0] <= k <= VS_STORE[1]:
            fund["variation_selectors"] += 1
            continue
        ud.append(ch)
    ren = "".join(ud)

    for noegle, flag in parkeret.items():
        ren = ren.replace(noegle, flag)

    # 4. Et zero-width-tegn inde i et ord er ikke et uheld.
    if re.search(r"\w[​‌‍⁠­]\w", tekst):
        fund["manipulation"] = True
    if fund["tag_tegn"] or fund["variation_selectors"] >= 3 or fund["usynlig_tekst"]:
        fund["manipulation"] = True

    # 5. Rapportér, fjern ikke.
    for linje in ren.split("\n"):
        s = linje.strip()
        if not s or len(s) > 400:
            continue
        if _instruktion(s):
            fund["instruktionslinjer"].append(s[:200])
    for m in BLANDET_SKRIFT.finditer(ren):
        o = m.group(0)
        if o not in fund["blandet_skrift"]:
            fund["blandet_skrift"].append(o)

    fund["usynlig_tekst"] = [t[:200] for t in fund["usynlig_tekst"]]
    fund["instruktionslinjer"] = fund["instruktionslinjer"][:20]
    fund["blandet_skrift"] = fund["blandet_skrift"][:20]
    return unicodedata.normalize("NFC", ren), fund


def dom(fund: dict) -> str:
    """Én linje, der kan læses uden at åbne rapporten."""
    if fund["manipulation"]:
        return "ADVARSEL: usynlige tegn tyder på manipulation, læs rapporten"
    if fund["instruktionslinjer"]:
        return f"se efter: {len(fund['instruktionslinjer'])} instruktionsformede linjer"
    if fund["blandet_skrift"]:
        return f"se efter: {len(fund['blandet_skrift'])} ord med blandet skrift"
    if fund["usynlige"]:
        return "ren, enkelte usynlige tegn fjernet"
    return "ren"


def _tom(fund: dict) -> bool:
    return not (
        fund["usynlige"]
        or fund["tag_tegn"]
        or fund["variation_selectors"]
        or fund["usynlig_tekst"]
        or fund["instruktionslinjer"]
        or fund["blandet_skrift"]
    )


def main() -> int:
    p = argparse.ArgumentParser(description="Rens en jobannonce før en model læser den.")
    p.add_argument("--in", dest="ind", help="fil ind, ellers stdin")
    p.add_argument("--out", help="fil ud, ellers stdout")
    p.add_argument("--mappe", help="rens hver .md-fil i mappen på stedet")
    p.add_argument("--json", action="store_true", help="rapport som JSON")
    a = p.parse_args()

    if a.mappe:
        mappe = Path(a.mappe)
        if not mappe.is_dir():
            print(f"tekstport: {a.mappe} er ikke en mappe", file=sys.stderr)
            return 1
        rapport, raa, rensede = {}, 0, 0
        for fil in sorted(mappe.rglob("*.md")):
            t = fil.read_text(encoding="utf-8", errors="replace")
            ren, fund = rens(t)
            raa += 1
            if ren != t:
                fil.write_text(ren, encoding="utf-8")
                rensede += 1
            if not _tom(fund):
                fund["dom"] = dom(fund)
                rapport[fil.name] = fund
        sammenfatning = {
            "filer": raa,
            "aendret": rensede,
            "med_fund": len(rapport),
            "manipulation": sorted(n for n, f in rapport.items() if f["manipulation"]),
            "fund": rapport,
        }
        if a.json:
            print(json.dumps(sammenfatning, ensure_ascii=False, indent=2))
        else:
            print(f"tekstport: {raa} filer, {rensede} ændret, {len(rapport)} med fund")
            for navn, f in rapport.items():
                print(f"  {navn}: {f['dom']}")
                for linje in f["instruktionslinjer"]:
                    print(f"      instruktionsformet: {linje}")
                for t in f["usynlig_tekst"]:
                    print(f"      usynlig tekst: {t}")
        return 0

    tekst = (
        Path(a.ind).read_text(encoding="utf-8", errors="replace")
        if a.ind
        else sys.stdin.read()
    )
    ren, fund = rens(tekst)
    fund["dom"] = dom(fund)

    if a.out:
        Path(a.out).write_text(ren, encoding="utf-8")
    else:
        sys.stdout.write(ren)

    if a.json:
        print(json.dumps(fund, ensure_ascii=False, indent=2), file=sys.stderr)
    else:
        print(f"tekstport: {fund['dom']}", file=sys.stderr)
        for linje in fund["instruktionslinjer"]:
            print(f"  instruktionsformet: {linje}", file=sys.stderr)
        for t in fund["usynlig_tekst"]:
            print(f"  usynlig tekst: {t}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
