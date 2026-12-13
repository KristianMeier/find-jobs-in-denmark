# Fra CV til profil

Læses i trin 0. Resultatet er `profil.md` i brugerens mappe, og afgørelsen af hvilke portaler
der køres.

Alt herunder er udledt af CVet. **Opfind ikke noget.** Står der ikke en by i CVet, så spørg
efter den. En profil med gættede felter søger efter en anden person end den, der sidder der.

## 1. CVet til tekst

```bash
python3 scripts/cv_tekst.py <cv-fil> --out cv.md
```

Den klarer docx, pdf, md og txt. Får du ingen tekst ud af en pdf, er den sandsynligvis
skannet. Sig det til brugeren og bed om en anden fil. **Gæt ikke indholdet ud fra filnavnet.**

## 2. Er det et IT-CV?

Dette afgør, om it-jobbank og The Hub køres. De to portaler indeholder udelukkende
IT-stillinger, så for en jurist eller en logistikchef er de spildt tid, og for en udvikler er
de en femtedel af alle fundne job.

Afgør i denne rækkefølge og stop ved første træf.

### A. Titlen afgør det

Har personen haft en stilling, hvis titel indeholder et af disse ord, er svaret **ja**:

```
udvikler · developer · programmør · programmer · software engineer · software architect
systemudvikler · frontend · backend · fullstack · full stack · devops · sre
data engineer · machine learning · ml engineer · ai engineer · it-arkitekt
solution architect · tech lead · platform engineer · embedded
```

Det er det stærkeste signal, og det er gratis. En titel er noget, en arbejdsgiver har skrevet.

### B. Udviklingsværktøjerne afgør det

Tæl **forskellige** ord fra denne liste i hele CVet:

```
sprog:      python java c# typescript javascript golang go rust kotlin swift scala php
            ruby c++ objective-c dart elixir
rammeværk:  react vue angular svelte .net dotnet spring django flask node express rails
            laravel fastapi
værktøj:    git github gitlab docker kubernetes terraform ansible jenkins ci/cd
            github actions helm grafana prometheus
```

**Tre eller flere forskellige** ord er **ja**. Ét eller to er **usikker**.

### C. Grænseværktøjerne giver usikker, ikke ja

Disse ord gør **ikke** et CV til et IT-CV, hvor mange der end står:

```
sap · erp · excel · power bi · tableau · qlik · salesforce · dynamics · sharepoint
jira · confluence · office · navision · business central · wms · tms
```

De hører til forretningssiden. En disponent, en controller og en indkøber har dem alle.
Tælles de med, bliver halvdelen af alle danske CVer et IT-CV, og de to IT-portaler fyldes
med job, brugeren ikke kan søge.

**SQL, Power BI og Python i samme CV uden en IT-titel er `usikker`, ikke `ja`.** En
dataanalytiker kan have gavn af it-jobbank og sjældent af The Hub, og det kan CVet ikke
afgøre alene.

### D. Hvad du gør ved usikker

Stil **ét** spørgsmål, med tappebare valg hvis du har værktøjet til det:

> Skriver du selv kode i dit arbejde, eller bruger du værktøjer, andre har bygget?

- *Jeg skriver kode* → IT ja, kør alle fem portaler
- *Jeg bruger værktøjer* → IT nej, kør de tre
- *Lidt af begge* → IT ja, men skriv i `profil.md`, at IT-portalerne er på prøve, og mål dem.
  Giver de under fem procent nye job på to kørsler, så sluk dem.

Er brugeren ikke til stede, så vælg **ja** og skriv valget i versionsfanen. To ekstra portaler
koster tid. Et overset job koster et job.

### Målt på tre rigtige CVer, 13-12-2026

| CV | Hvad testen fandt | Afgørelse | Rigtigt |
|---|---|---|---|
| Softwareudvikler, markdown | A: 5 titelord (udvikler, developer, full-stack, devops, tech lead). B: 15 værktøjer | **ja** | ja |
| Supply chain, markdown | A: 0. B: 0. C: 5 grænseværktøjer (erp, excel, power bi, sap, vba) | **nej** | ja |
| Supply chain, docx på engelsk | A: 0. B: 0. C: samme 5 | **nej** | ja |

Det tredje CV var med for at prøve docx-læseren og et engelsk CV på én gang. 4.024 tegn ud.

**Liste C er grunden til, at det virker.** Begge supply chain-CVer har fem forretningsværktøjer
og nul udviklingsværktøjer. Tælles `sql`, `power bi` og `vba` som IT, bliver de til IT-CVer, og
brugeren får to portaler fulde af job, han ikke kan søge. Testen er bygget sådan fra starten,
og tallene herover er, hvad den gav, første gang den blev kørt.

## 3. Søgeordene

### Titelord, 6 til 12 stykker

Kommer fra **de stillinger, personen har haft**, ikke fra hvad han kan. Normalisér hver titel:
fjern Senior, Junior, Lead, Principal, II, og fjern firmaets eget påhæng.

**Skriv hvert kerneord på både dansk og engelsk.** Jobnet er overvejende dansk, LinkedIn
overvejende engelsk, Jobindex begge. Målt på en IT-profil: `udvikler` gav 131 hits på Jobnet,
`software engineer` gav 22, og de fandt forskellige job. Havde kun det ene været med, var
resten aldrig dukket op.

| Fag i CVet | Titelord, dansk og engelsk |
|---|---|
| Softwareudvikling | udvikler, programmør, software engineer, software developer, backend, frontend, fullstack, devops |
| Supply chain | disponent, planlægger, supply chain, demand planner, logistik, lagerstyring, vareforsyning |
| Indkøb | indkøber, category manager, procurement, sourcing, buyer |
| Økonomi | controller, regnskab, financial controller, bogholder, finance |
| HR | hr-konsulent, hr partner, rekruttering, talent acquisition |

Tabellen er eksempler, ikke en udtømmende liste. Står der et fag i CVet, som ikke er her, så
byg ordene på samme måde: funktionen, ikke branchen.

### Et ord, der er en stump af andre titler, er støj

Målt 05-12-2026: ordet `agent` gav 76 hits på Jobindex, hvoraf **44 var Sales Agent og Ramp
Agent**. Det blev kasseret. Et ord skal kunne stå alene som en stillingsbetegnelse.

Tjek hvert ord mod dette, før du søger: findes ordet som et helt andet jobs titel i et andet
fag? Så sæt det i anden række og mål det, i stedet for at bruge det fra starten.

### Værktøjsord, anden række

Kun værktøjer, der optræder i **stillingstitler** i faget. Målt på en IT-profil 11-12-2026:

| Ord | Hits | Nye job ordet alene gav | Beholdt |
|---|---|---|---|
| `python` | 119 | mange | ja, fordi "Python Developer" er en titel |
| `llm` | 18 | 5 | ja |
| `mcp` | 12 | 2 | ja |
| `angular` | 8 | 0 | nej |
| `rag` | 6 | 0 | nej |

**Mønsteret:** et værktøj, der står i titler, er et godt søgeord. Et værktøj, der kun står i
kravlisten, er et dårligt søgeord, fordi de job alligevel bliver fundet af titelordene. Start
derfor med titelordene og læg værktøjsordene til som anden række, der skal bevise sig selv.

## 4. De øvrige felter

| Felt | Hvor det kommer fra | Hvis det mangler |
|---|---|---|
| `by` | Adressen i CVet | Spørg. Jobindex kræver den i URLen |
| `radius` | 50 km som udgangspunkt | Sig hvad du valgte |
| `aar_erfaring` | **Sum af ansættelsesperioderne**, ikke år siden eksamen | Spørg |
| `sprog` | CVets eget sprog, plus sprog nævnt i CVet | Antag dansk og engelsk |
| `uddannelse` | Højeste fuldførte, og hvornår | Udelad feltet |
| `fravalg` | **Kun hvad brugeren selv har sagt** | Lad være tom |

`aar_erfaring` er let at få forkert. Et CV med eksamen i 2015 og tre års pause giver 8 år siden
eksamen og 5 års erfaring. Reglen i `vurdering.md` bruger tallet, så en fejl her flytter
vurderingen på hvert enkelt job.

**`fravalg` opfindes aldrig.** Har brugeren ikke sagt, at en branche eller en arbejdsgiver er
udelukket, er der ingen fravalg. Det er bedre at vise et job, han afviser på et sekund, end at
skjule et, han ville have søgt.

## 5. profil.md, formatet

```markdown
# Profil, udledt af CV den <dato>

| Felt | Værdi |
|---|---|
| fag | softwareudvikling |
| er_it | ja (signal A: titlen "Softwareudvikler") |
| by | <by> |
| radius | 50 km |
| aar_erfaring | 6 |
| sprog | dansk, engelsk |
| portaler | jobnet, jobindex, linkedin, it-jobbank, thehub |

## Titelord
udvikler · programmør · software engineer · software developer · backend · frontend ·
fullstack · devops

## Værktøjsord, anden række
python · java · typescript · react

## Fravalg
Ingen oplyst.

## Hvad CVet viser, til brug i trin 4
<titler, arbejdsgivere, perioder, og hvad personen leverede. Dette er det, annoncens
krav slås op i. Uden det kan en vurdering kun afvise, ikke argumentere.>
```

**Ingen telefonnummer, mail, adresse eller fødselsdato i `profil.md`.** By er nok til at søge
med. Filen bliver læst højt i hver kørsel, og den skal kunne vises frem uden at afsløre mere
end nødvendigt.
