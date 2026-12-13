# find-jobs-in-denmark

Et plugin til Claude Code og Claude, der finder job i Danmark ud fra dit CV.

Du giver **to ting**. Resten finder det selv ud af.

1. **Dit CV.** docx, pdf, md eller txt.
2. **Claude in Chrome**, slået til og logget ind på LinkedIn.

Så udleder det selv søgeordene fra CVet, søger på portalerne, henter hver annonce ned som en
tekstfil og vurderer hvert job på annonceteksten mod dit CV. Du får en liste med SØG, MÅSKE,
HENVENDELSE eller NEJ pr. job, fire krav fra annoncen og et `Hvorfor`, du kan efterprøve.

## Portalerne

| Portal | Køres | Dækker |
|---|---|---|
| Jobnet | altid | Alle fag. Statens portal, cirka 21.000 aktive opslag |
| Jobindex | altid | Alle fag. Danmarks største |
| LinkedIn | altid | Alle fag |
| it-jobbank | kun hvis CVet er et IT-CV | Kun IT |
| The Hub | kun hvis CVet er et IT-CV | Kun IT og startups |

De tre første er fagneutrale: en logistikchef, en jurist og en sygeplejerske finder alle deres
job der. De to sidste indeholder udelukkende IT-stillinger, så pluginnet tænder dem kun, når
CVet er et IT-CV.

**IT-testen er ren optælling, ikke en fornemmelse.** En IT-titel i en tidligere stilling
afgør det. Ellers tælles udviklingsværktøjer, og tre forskellige er nok. Forretningsværktøjer
som SAP, ERP, Excel, Power BI og SQL tæller **ikke**, for ellers bliver halvdelen af alle
danske CVer et IT-CV. Er svaret usikkert, stiller pluginnet ét spørgsmål.

Målt på tre rigtige CVer: et udvikler-CV gav ja, to supply chain-CVer gav nej, hvert af dem
med fem forretningsværktøjer og nul udviklingsværktøjer.

## Sådan kommer du i gang

```bash
# installer pluginnet i Claude Code
/plugin install KristianMeier/find-jobs-in-denmark

# eller klon og peg på mappen
git clone https://github.com/KristianMeier/find-jobs-in-denmark
```

Så siger du til Claude:

> Find job til mig. Mit CV ligger her: ~/cv.docx

## Hvad der ligger hvor

Dine data bliver **ikke** skrevet i pluginmappen. De hører i din egen mappe:

| Fil | Hvad den er |
|---|---|
| `profil.md` | Fag, søgeord, by, år erfaring, udledt af CVet. Ingen telefon, mail eller adresse |
| `maaling.json` | Hvad hvert søgeord gav på hver portal, kørsel for kørsel |
| `brutto-<dato>.csv` | Bruttolisten, før annoncerne hentes |
| `<dato>/*.md` | De hentede annoncer, én fil pr. job |

Derfor kan to personer bruge samme plugin uden at deres data mødes.

## Søgeordene beskærer sig selv

Et CV giver gerne 40 mulige søgeord, og de fleste af dem henter de samme job. Pluginnet måler
hvert ord pr. portal: antal hits, hvor mange job **kun** det ord fandt, og hvor stor en andel
af dets hits titelporten smed væk. Tallene står i `maaling.json` og beskærer listen næste
gang.

Nul nye job to kørsler i træk, så ryger ordet ud, og det bliver skrevet ned med tallene, der
fjernede det. Målt på en IT-profil: `angular` gav 8 hits og 0 nye job, `llm` gav 18 hits og 5
nye. Det er forskellen mellem et ord, der betaler sig, og et der ikke gør.

## Tekstporten

Hver hentet annonce renses, før en model læser den. En jobannonce er tekst, en fremmed har
skrevet, og den bliver læst side om side med dit CV.

Porten fjerner usynlige tegn, Unicode tag-tegn og variation selectors, som kan stave en hel
sætning, ingen kan se, men som en sprogmodel læser som almindelig tekst. Den citerer linjer,
der er formet som en instruktion til en agent, og ord, der blander latinske bogstaver med
kyrilliske. 39 prøver i `scripts/test_tekstport.py` holder den fast, og halvdelen af dem er
sætninger, der **ikke** må melde noget, fordi en port, der melder hver tredje annonce, ikke
bliver læst.

Ideen er fra `posting_guard.py` i
[ai-job-search](https://github.com/ai-job-search-dev/ai-job-search). Koden er skrevet fra
grunden.

## Hvad pluginnet ikke gør

- **Det logger aldrig ind for dig.** Møder det en login-side eller en CAPTCHA, stopper det og
  beder dig om at logge ind.
- **Det søger ingen job for dig.** Det finder og vurderer. Det trykker ikke Ansøg, Easy Apply,
  Gem eller Send.
- **Det skriver ikke ansøgninger.** Det er en anden opgave.
- **Det omgår ikke portalernes vilkår.** Jobnet og LinkedIn læses gennem browseren, som en
  person ville, ikke gennem udokumenterede endpoints.

## Om målingerne i referencerne

Hvert tal i `references/` har en dato og en beskrivelse af, hvad der blev målt. Det er med
vilje: et tal uden en måling er et gæt, og et gæt, der står i en reference, bliver læst som en
sandhed af den næste, der åbner filen.

Når du har kørt pluginnet et par gange, passer tallene ikke længere på dig. De er målt på én
profil på én dato. Dine egne står i `maaling.json`.

## Status

Version 0.1.0. Portalmekanikken er arvet fra et plugin, der har kørt rigtige søgninger på alle
fem portaler, så faldgruberne er målt. CV-trinnet, målingen og tekstporten er nye og er prøvet
på rigtige CVer og rigtige annoncer, men ikke på en hel kørsel fra ende til anden endnu.

Mangler: en licens. Uden en licensfil er alle rettigheder forbeholdt, så hvis andre skal kunne
bruge det, skal der vælges en.
