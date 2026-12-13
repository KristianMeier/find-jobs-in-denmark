# it-jobbank, mekanik

**Version: it-jobbank v2 · 06-12-2026.** Skriv versionen i versionsfanen i regnearket, ikke som
første linje i en resultatfil.

**Alt i denne fil er målt i én forsøgskørsel** på it-jobbank.dk den 06-12-2026 mellem kl. 02:00
og 02:25, i en anden session end den, der byggede pluginnet. **Det er en første måling, ikke et
facit.** Først efter den anden kørsel kan metoden justeres på tal.

Computerworld it-jobbank kører på samme platform som Jobindex: den har `var Stash`, de samme
filtre og det samme søgefelt. Men den er lille, 161 job i alt, så **alt hentes, og der sorteres
lokalt.** Det er samme metode som på The Hub og af samme grund.

Kun søgedelen her er portalspecifik. Vurderingen står i `vurdering.md` og i profilen. Hvad der
hentes for hvem, står i `maaling.json`.

---

## SØGEDELEN

### Ingen tal i denne fil er et facit

Antallet af job og sider er målt den 06-12-2026 og ændrer sig. Læs `hitcount` i hvert svar.

### Sådan henter du en liste

Der er intet login. Åbn siden i browseren, og hent derefter med `fetch` fra siden:

```
https://www.it-jobbank.dk/jobsoegning
```

```js
const j = await fetch('/api/jobsearch/v3/?include_html=1&page=1').then(r => r.json());
```

Svaret har `hitcount`, `total_pages`, `page_size` og `results`. **Hent alle sider, og tjek, at
antallet af hentede job er lig `hitcount`.** Målt: 161 hentet, 161 unikke, `hitcount` 161.

Der er 25 job pr. side, og det kan ikke ændres. `page_size=100`, `pagesize=100` og `limit=100`
blev alle ignoreret. Hele portalen var syv sider.

**Alle 161 havde `h`-id.** Uoverensstemmelsen mellem `hitcount` og antal rækker, som
`jobindex.md` beskriver for `r`-id'er, blev ikke set her.

### Parametre, der virker

| Parameter | Eksempel | Målt |
|---|---|---|
| ingen | | 161 job |
| `geoareaid` | `15182` Storkøbenhavn | 98 job |
| `geoareaid` | `15187` Nordsjælland | 5 job |
| `geoareaid` gentaget | `15182` og `15187` | 101 job, en ELLER-søgning |
| `supid` | `24000012` gruppen Udvikling | 69 job |
| `subid` | `26001569` Backend udvikler | 26 job |
| `subid` gentaget | Frontend (8) og Machine Learning (18) | 23 job, en ELLER-søgning |
| `employment_type` | `1` Fastansættelse | 135 job |
| `workinghours_type` | `1` Fuldtid | 146 job |
| `employment_place` | `3` Hjemmearbejde muligt | 32 job |
| `q` | `developer` | 27 job, se søgefeltet nedenfor |
| `page` | `page=2` | |
| `include_html` | `1` | Jobkortet som HTML med et uddrag på cirka 400 tegn |

### To fælder

| Fælde | Hvad der sker |
|---|---|
| **Forkert parameternavn** | Bliver ignoreret. `jobcat=26001573` gav alle 161 job. Det ligner et resultat |
| **Gruppens id i `subid`** | `subid=24000012` gav HTTP 422. Grupper hedder `supid`, kategorier hedder `subid` |

**Kontrollen er den samme som på The Hub: `hitcount` skal ændre sig, når filtret ændrer sig.**
Gør den ikke det, blev filtret ignoreret, og du har hele portalen i hånden uden at vide det.

### Kategorier

Portalen har 12 grupper og 57 kategorier. De står på siden i
`window.Stash['jobsearch/result_app/list'].storeData.jobcategoryGroups` med id og navn.

Gruppen **Udvikling** er `supid=24000012` og rummer ti kategorier:

| Kategori | `subid` | Job 06-12-2026 |
|---|---|---|
| App udvikler | `26001568` | 0 |
| Backend udvikler | `26001569` | 26 |
| Data Warehouse / Database | `26001570` | 31 |
| DevOps | `26001529` | 13 |
| Embedded software | `26001571` | 2 |
| Frontend udvikler | `26001572` | 8 |
| Fullstack | `26001573` | 6 |
| Hardwareudvikler | `26001574` | 1 |
| Machine Learning | `26001575` | 18 |
| Udviklingschef | `26001550` | 5 |

**Et job har ingen kategori i svaret.** Hvilken kategori et job har, ved du kun, fordi du hentede
det med den kategori. Et job har ofte flere, så tallene kan ikke lægges sammen.

### Søgefeltet

Feltet virker som på Jobindex: **en ELLER-søgning på hele ord, i hele annonceteksten.**

| Søgning | Hits | Hvad det viser |
|---|---|---|
| `developer` | 27 | Kun 6 har ordet i titlen |
| `udvikler` | 106 | Rammer 106 af 161 job. Kun 3 har ordet i titlen |
| `developer udvikler` | 126 | Flere ord er ELLER |
| `software engineer` | 61 | Uden anførselstegn er det to ord med ELLER |
| `"software engineer"` | 9 | Anførselstegn giver en frase |
| `AI` | 72 | Hele ord, ikke delstreng. 16 har AI i titlen |
| `rust` | 0 | |

`udvikler` er lige så ubrugelig her som på Jobindex, hvor den gav 1461 af 1538 hits.

**Brug ikke søgefeltet som hovedvej.** Gruppen Udvikling er portalens egen inddeling og fandt
alle udviklerstillinger, hvor søgeordene missede. Tallene står i profilen.

### Jobkortet

Et job i en liste har `tid`, `headline`, `companytext`, `area`, `addresses` (med `city`),
`geoareaid`, `firstdate`, `lastdate`, `apply_deadline`, `apply_deadline_asap`, `share_url`,
`url`, `company.homeurl` og `html`.

- **`geoareaid` er en liste.** Står `15182` i den, ligger jobbet i Storkøbenhavn. Et job med
  flere arbejdssteder har dem alle.
- **`share_url` er annoncens adresse.** `url` er en sporingsadresse med søgningens id. Brug
  `share_url`.
- **`home_workplace` var `false` på alle 161.** Brug den ikke. Filtret `employment_place` gav 32
  job med hjemmearbejde.

### Annonceteksten ligger på portalen

**Det er forskellen til Jobindex, hvor teksten ligger hos arbejdsgiveren.** Teksten står i
annoncesidens kildekode som `<script type="application/ld+json">` med `"@type": "JobPosting"`,
med `description` som HTML, plus `title`, `datePosted`, `validThrough`, `employmentType`,
`hiringOrganization` og `jobLocation`.

Målt: alle 161 annoncer havde den, og teksten var mellem 1963 og 10136 tegn.

**Læg `share_url` i CSV'en i trin 3**, så annoncerne hentes ned med resten. Ruten står i
`hent-annoncer.md`.

**Læs ikke teksten fra den synlige side.** Siden slutter med "Jobs at the company" og "Similar
job ads" med titlerne på andre annoncer. Annoncen for Software Developer hos Everllence sluttede
med titlen "Backend Developer - .NET, Azure and AI", og så ser den ud til at handle om AI.

### Batches

Tre samtidige kald med 150 ms pause mellem hvert gav ingen fejl: 161 annoncesider to gange på
it-jobbank og 161 opslag på jobindex.dk. Hårdere er ikke prøvet.

---

## Link og frist på it-jobbank

### Ansøg-linket går gennem portalen

På annoncesiden står knappen "Apply" eller "Ansøg" med adressen `/c?t=e<nummer>&ctx=w`. Den
sender videre til arbejdsgiverens ansøgningsside.

- **157 af 161 annoncer havde linket.** Fire havde ikke.
- **Målet kan ikke læses med `fetch`.** Det er en viderestilling til et andet domæne. Linket
  skal åbnes i browseren, og det gøres kun for SØG og MÅSKE.
- **`Link er portalens` er ja**, indtil linket er åbnet og firmaets adresse er læst.

### Fristen står i et felt

| Felt | Indhold | Målt |
|---|---|---|
| `apply_deadline` | Ansøgningsfristen som dato | 71 af 161 |
| `apply_deadline_asap` | `true`, når annoncen siger snarest muligt | 90 af 161 |
| `lastdate` og `validThrough` | Dagen annoncen forsvinder fra portalen | Alle 161. **Ikke en frist** |

**Skriv `apply_deadline` i Frist med kilden "it-jobbank".** For de 90 uden dato står der
"snarest" i annoncen.

**`validThrough` er samme fælde som The Hubs `expirationDate`.** Den er aldrig en frist. Målt
05-12-2026 på The Hub: Devin-annoncen havde udløb 45 dage efter opslaget, og teksten nævnte
ingen frist. Skriv den ikke i fristfeltet.

### Den hentede fil har udløbsdatoen i fristfeltet, ikke fristen

**Målt 06-12-2026 på 18 it-jobbank-annoncer hentet med `download_jobs.py`.** Scriptet læser
`validThrough` fra `JobPosting` og skriver den i `ansoegningsfrist`. Sammenlignet med portalens
eget `apply_deadline`:

| | Antal |
|---|---|
| Filens dato er portalens udløb, og den rigtige frist er "snarest" | **12** |
| Filens dato er den rigtige, fordi `apply_deadline` og udløb er ens | 6 |

**De 6 enige er det farlige.** De får fejlen til at ligne et resultat. Semler IT fik 3. januar
2027 i filen, mens portalen siger "snarest"; Metroselskabet fik 21. december i filen, og det er
rigtigt. Begge kom fra samme felt.

**Tag fristen fra `apply_deadline` i API-svaret, aldrig fra den hentede fil.** Er
`apply_deadline_asap` sat, skriv "snarest". Filens `ansoegningsfrist` skal ignoreres for
it-jobbank.

---

## Dette er målt 06-12-2026

### Id'erne er ikke Jobindex' id'er

**Samme annonce har et andet id på Jobindex.** Alle 161 `tid` fra it-jobbank gav 404 på
`jobindex.dk/jobannonce/<tid>`. Semler IT's Forward Deployed AI Engineer er `h1722239` på
it-jobbank og `h1722318` på Jobindex. Begge portaler bruger `h` foran, så id'erne ligner
hinanden, og **en fletning på id finder ingen dubletter og fejler ikke.**

Fletningen skal derfor ske på titel og firma, som `sammenflet.md` beskriver.

**Firmanavnet er heller ikke altid det samme.** Seks job stod under rekruttøren på it-jobbank og
under kunden på Jobindex, eller omvendt: Recruit IT og CountMatters, Leadr ApS og Inmobile ApS,
Forsvarsministeriets Materiel- og Indkøbsstyrelse og Forsvaret.

**Målt 06-12-2026 i pluginsessionen:** Semler IT's Forward Deployed AI Engineer stod i joblisten
som nr. 119 under firmanavnet **Semler Gruppen**. En fletning, der kræver at firmanavnet matcher,
kaldte den ny. Den slap kun igennem, fordi titlen var ens ord for ord. **Læs
firmanavnelisten i `sammenflet.md`, før du afgør, om et it-jobbank-job er nyt.**

### Overlap med de andre portaler

Alle 161 job blev sammenlignet på titel og firma med joblisten fra Jobindex, LinkedIn og Jobnet
den 05-12-2026 (538 job) og med The Hub-arket (147 job).

| | Antal |
|---|---|
| Går igen i joblisten | 21 |
| Går igen i The Hub-arket | 0 |

**Overlappet er lille, fordi joblisten kun dækker Storkøbenhavn og kun udviklerord.** Hvad
portalen gav af nye job, står i `maaling.json`.

### Den indbyggede browser kapper ikke svaret

Kørslen blev lavet i den indbyggede browser. Ét svar på 168.060 tegn med alle 161 job kom hele
vejen igennem. `thehub.md` beskriver, at Claude in Chrome skærer svar over 50 KB væk. Den grænse
blev ikke set her.

---

## Hvis noget driller

### Faldbakken

`/api/jobsearch/v3/` er portalens eget interne kald. Det er udokumenteret og kan ændres uden
varsel.

**Mangler `hitcount`, eller giver et kald nul job, så er det ikke nul job.** Åbn
`https://www.it-jobbank.dk/jobsoegning?page=N` i browseren. Jobkortene ligger i
`window.Stash['jobsearch/result_app/list'].storeData.searchResponse`, som på Jobindex. Skriv i
afleveringen, at faldbakken blev brugt.

### Det, der ikke er målt

- Hvor ansøg-linkene fører hen
- Om portalen får `r`-id'er som Jobindex
- Om listen ændrer sig fra dag til dag
- Hentning fra shellen. Portalen er blokeret af proxyen som de fire andre, målt 05-12-2026
