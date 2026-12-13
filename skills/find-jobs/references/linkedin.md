# LinkedIn, mekanik

**Version: LinkedIn v6 · 30-11-2026.** Skriv versionen i versionsfanen i regnearket.

LinkedIn skiftede til semantisk søgning i november 2026. Alt under "Søgningen" er målt
30-11-2026 og erstatter det, der stod i v5. Rettes noget her, så skriv datoen ved siden af.

**Ændret 05-12-2026. Annonceteksten hentes ikke længere her.** Jobkortet har ingen
annoncetekst, så denne fil dækker kun høsten af listen, altså SKILL.md trin 1. Teksten hentes i
trin 3 for alle job på én gang med `scripts/download_jobs.py`, og LinkedIns gæstevisning rummer
hele annoncen uden login. Se `hent-annoncer.md`.

**Alt i denne fil under "Trin 2" er nu fallback**, til brug når downloaden fejlede for et
enkelt job. Det er stadig rigtigt, og det er stadig dyrt: den 05-12-2026 blev 233 LinkedIn-job
læst ét ad gangen gennem iframes, og output blev klippet ved cirka 1000 tegn pr. kald.
**Spring aldrig downloaden over for at bruge den rute i stedet.**

Søgeordene står i profilen, ikke her.

---

## SØGEDELEN

### Forudsætninger

**Du skal være logget ind.** Uden login rammer du gæsteruten, som giver under en femtedel
af resultaterne og ingen brugbar paginering.

**Brug den indbyggede browser.** Portalerne kan ikke nås fra shellen: curl får 403 fra
proxyen, både i skyen og på maskinen.

**Bed brugeren vise browserruden (Ctrl+Shift+B).** Er ruden skjult, bremser browseren
timere i baggrunden, og en LinkedIn-side kan tage op til et minut. Kan ruden ikke vises,
så vent med en funktion bygget på `MessageChannel` i stedet for `setTimeout`, som bliver
droslet. Målt 30-11-2026.

### Søgningen

**Returnér hver sides data i det kald, der henter den.**

Det er den vigtigste regel på siden. LinkedIn rydder `localStorage`, `sessionStorage`,
`window.name` og alle JavaScript-variabler ved hvert sideskift. Den 30-11-2026 kostede det
en hel kørsel af `supply chain` på 368 kort.

Den booleske rute navigerer én gang pr. side (`&start=` i spring af 25), så der *kan* ikke
gemmes noget mellem sider. Læs kortene, og returnér dem i samme kald. Saml listen uden for
browseren.

**Nødløsning, hvis boolesk ikke kan køres:** naviger én gang, og skift derefter søgeord i
sidens eget søgefelt. Så overlever variablerne, men søgningen er semantisk, `OR` ignoreres,
og hvert ord koster 15 sider i stedet for 13 for en hel streng.

Første side:

```
https://www.linkedin.com/jobs/search/?keywords=<ord>&geoId=90009617
```

`&geoId=90009617` giver "København og omegn". Parameteren forsvinder fra adressen, når du
søger videre via søgefeltet, men lokationen bliver stående. Tjek at der står "København og
omegn" øverst, før du går videre.

**Anførselstegn virker ikke længere som frase.** Den semantiske søgning behandler dem som
almindelige ord. Målt 30-11-2026: `"operations manager"` gav 996 kort og
`"operational excellence"` 868. Skriv ordene uden anførselstegn, og regn med støj.

### Ruten: boolesk søgning ved direkte navigation

**Besluttet 01-12-2026. Dette er trin 1 på LinkedIn.** Profilen holder de tre strenge.

Sidens eget søgefelt er semantisk og ignorerer boolesk syntaks, fordi det selv sætter
`origin=SEMANTIC_SEARCH_LANDING_PAGE` i adressen. Navigerer du derimod direkte til
`/jobs/search-results/` med strengen i `keywords`, bliver `OR` respekteret:

```
https://www.linkedin.com/jobs/search-results/?keywords=%28%22supply%20chain%22%20OR%20forsyningsk%C3%A6de%20OR%20logistik%29&start=0
```

| | Målt |
|---|---|
| `OR` ved direkte navigation | **virker** |
| `OR` skrevet i sidens søgefelt | ignoreres |
| `NOT` | **ignoreres** — målt 3 gange: `supply chain NOT planner` gav stadig "Supply Chain Planner" som nr. 4 |
| `location=Denmark` | ignoreres — LinkedIn beholder det lokationsfilter, der stod i forvejen |
| `&start=25, 50, 75 ... 200` | **virker** — 25 nye job pr. side hele vejen |

**"Næste"-knappen forsvinder, længe før resultatsættet er tømt.** Det kostede mig en
forkert konklusion den 01-12-2026: jeg læste de 25 kort på første side, så at knappen var
væk, og konkluderede et loft på 25. Der var 476. Stol aldrig på knappen; paginér med
`&start=`.

Tre OR-strenge, kørt `start=0..200`, gav den 01-12-2026 **476 unikke annonce-id ud af 27
sidevisninger**, heraf 389 relevante efter et mekanisk støjfilter. De fjorten enkeltord
gav 724 relevante ud af cirka 150 sidevisninger. Det er tre gange flere relevante job pr.
sidevisning. Ingen af de tre strenge var tømt ved `start=200`.

**Strengene indeholder præcis de samme fjorten ord som den gamle ordliste.** Kontrolleret
ord for ord 01-12-2026: mængderne er identiske. Der er intet dækningstab på ordniveau, og
derfor er boolesk nu ruten, ikke et alternativ. Strengene står i profilen, ikke her.

**Hvad vi stadig ikke ved:** om de tre strenge kørt til bunden når over de 724 relevante job,
enkeltordene fandt. Boolesk er målt billigere, ikke målt dybere. Målingen ligger i
`6-rapporter/ny-LinkedIn-boolean-research.xlsx`.

### Hvor dybt skal hvert ord køres

**Færre ord, kørt helt i bund.** Besluttet 30-11-2026. LinkedIn kører kun profilens
LinkedIn-liste, ikke hele søgeordslisten. De øvrige ord køres på Jobindex og Jobnet, hvor en
søgning koster sekunder i stedet for sider.

**Stopkriteriet "Næste forsvinder" kan ikke bruges.** Det indtræffer først efter 35 til 40
sider, fordi den semantiske søgning altid kan finde noget mere, der ligner lidt.

**Stop i stedet på udbyttet: tre sider i træk uden et eneste nyt kort, der overlever
titelscreeningen.** Kør mindst 6 sider, uanset hvad. Noter hvilken side du stoppede på, og
hvilken side det sidste fund lå på. Markdown-ruten kørte `supply chain` 15 sider den
30-11-2026 og fandt fem job på side 8 til 13: Celonis to gange, Emendo, Scandinavian Tobacco
Group og PwC. Et fast loft på 6 sider ville have tabt dem alle fem.

**Noter sidetallet for hvert fund** i kolonnen `Fundet af`. Uden det kan stopreglen aldrig
efterprøves. Ligger der i tre kørsler i træk ingen fund efter side 8, kan reglen strammes.

Navigerer du alligevel: læg 25 til `start` for hver side.

```
https://www.linkedin.com/jobs/search/?keywords=<ord>&start=25
```

### Sidetallene i bunden er et glidende vindue

Knapperne nederst viser kun tre sidetal ad gangen, og vinduet flytter sig: på side 1 står
der "1 2 3", på side 3 står der "2 3 4". **Du kan altså ikke læse det samlede sidetal af
knapperne.** Logget ind skriver LinkedIn kun "99 + resultater" og opgiver aldrig et
præcist antal.

**"Næste" reagerer på programmatiske klik.** Målt 26-11-2026: `knap.click()` flyttede
`start` fra 0 til 25 og hentede en ny side kort. Det er kun jobkortene i listen, der ikke
reagerer, og dem behøver man ikke klikke på længere.

### Trin 1 — hent listen

Venstre rude er en **virtualiseret liste**: kortene findes først i siden, når de
er rullet frem. Rul listen igennem på hver side og saml kortene op undervejs.

**Find ikke kortene på klassenavne.** LinkedIn bruger genererede klassenavne som
`ekfayq` og `ekfkdm`, der skifter ved hver udrulning af sitet. Find listen
strukturelt: det element, hvis børn er mange og hver især indeholder en jobtitel,
et firmanavn og en by. Nogle børn er tomme pladsholdere fra virtualiseringen.

**Kortteksten gentager titlen.** Linjerne er typisk: `Titel (Verificeret job)`,
`Titel`, `Firma`, `By`, `N dage siden`. Fjern dubletlinjer, før du læser felterne,
ellers bliver firmanavnet sat til titlen.

Jobkortet giver fire ting: **titel, firma, by og alder i dage.** Ingen
annoncetekst, ingen indrykningsdato, ingen ansøgningsfrist.

Derfor er trin 1 en ren titelscreening. **Vær large, men brug fravalgslisten.**

**Sikre NEJ på titlen alene:** chauffør, lager, pluk og pak, terminal, butik,
studiejob, praktik, graduate og elev, ren planlægger (Demand Planner, Supply
Planner, disponent), ren indkøber eller category buyer, IT-udvikler og arkitekt,
økonomi og controller, HR. Det er de hårde fravalg i `vurdering.md` anvendt på
titlen. **Alt andet åbnes i trin 2.**

Dette er en regel og ikke en kvote, så den skalerer, næste gang der er 600 kort.
Målt 26-11-2026 gav den 106 åbnede annoncer ud af 392 kort. Den gamle formulering
"alt andet åbnes" ville have givet omkring 300, hvilket ikke kan nås i én session
uden at vurderingerne bliver slappere hen mod slutningen. En anden kørsel åbnede
kun 15, og det var for lidt: den overså blandt andet, at LIEWOOD kræver told,
Business Central og fashion-erfaring.

**Siger titlen ingenting, så åbn den.** Flere danske annoncer har en overskrift i
stedet for en titel, fx "Vil du skabe værdi, hvor forretning og kernesystemer
mødes?". Den kan ikke fravælges på titlen, og en uklar titel er ikke et fravalg.

### Trin 2, nu fallback: læs annoncen i browseren

**Brug kun dette afsnit, når `download_jobs.py` ikke fik jobbet med**, altså når det står i
`_ikke-hentet.md`, eller når `uv` ikke virker på maskinen. Normalvejen er trin 3 i SKILL.md.

**Jobkortene i listen reagerer ikke på programmatiske klik.** LinkedIns
grænseflade er bygget i React og accepterer kun ægte musehændelser på kortene, så
ruden til højre skifter ikke, og du risikerer at læse den forrige stillings tekst
uden at opdage det. ("Næste"-knappen er en undtagelse, se ovenfor.)

**Men du behøver ikke klikke.** Job-id'et står på kortet, se nedenfor, og annoncen
hentes direkte på `https://www.linkedin.com/jobs/view/<id>/`.

**Brug i stedet titelsøgningen.** Søg på den præcise titel i anførselstegn, så er
stillingen automatisk valgt i højre rude, og hele annonceteksten står der:

```
https://www.linkedin.com/jobs/search/?keywords=%22<den præcise titel>%22 <firmanavn>
```

**Skriv firmanavnet med.** På ren titel rammer almindelige titler et tilfældigt
firma: `"Senior consultant"` alene gav et andet hus end Slimstock.

### ⚠ Søgelinket er et værktøj til at læse annoncen. Det er aldrig et resultat

**Kun direkte annoncelinks må stå i Link-kolonnen.** Et søgelink peger på en
resultatliste, ikke på et opslag. Listen ændrer sig fra dag til dag, den vælger selv
det første kort, og den er tom, når opslaget lukker. Et søgelink i kolonnen ser ud
som et link og er det ikke.

```
NEJ   https://www.linkedin.com/jobs/search/?keywords=%22Market%20Business%20Partner%2C%20Supply%20Chain%22
JA    https://www.linkedin.com/jobs/view/4490633571/
JA    https://dk.linkedin.com/jobs/view/market-business-partner-supply-chain-at-nestl-4490633571
```

De to JA-former er det samme link. LinkedIn slår op på tallet til sidst, så teksten
foran er kosmetisk: et bevidst forkert stavet slug åbnede stadig det rigtige opslag.
Den korte form er at foretrække, fordi der er mindre, der kan blive forkert.

**Sådan laves det direkte link:**

1. Navigér til titelsøgningen ovenfor, med firmanavn.
2. Vent, til sidens titel har formen `Titel | Firma | LinkedIn`. Før det står der
   bare `Job | LinkedIn`, og så er siden ikke færdig.
3. Læs `currentJobId` ud af adressen, og læs `document.title`.
4. **Sammenlign firmaet i sidetitlen med firmaet i rækken.** Stemmer det ikke, er
   det et andet job, og id'et skal kasseres. Det er hele kontrollen — `currentJobId`
   er bare det kort, LinkedIn selv valgte først.
5. Byg `https://www.linkedin.com/jobs/view/<id>/`.

**Jobkortene kan læses fra DOM'en, men ikke med de oplagte selektorer.**
`a[href*="/jobs/view/"]`, `[data-occludable-job-id]` og `[data-job-id]` gav alle nul
elementer, logget ind, 26-11-2026. Det fik mig til at konkludere, at listen var
virtualiseret. Det var forkert. Kortene bærer attributten `componentkey`:

```js
[...document.querySelectorAll('[componentkey^="job-card-component-ref-"]')]
  .map(e => ({ id: e.getAttribute('componentkey').split('-').pop(),
               tekst: e.innerText.split('\n').map(s=>s.trim()).filter(Boolean) }))
```

Tallet til sidst er job-id'et, og kortets tekst giver titel og firma. **Attributten
optræder to gange per kort**, så listen skal dubletfjernes på id. Målt 26-11-2026:
50 kort på første side.

**Med id'et fra kortet er titelsøgningen overflødig.** Gå direkte til
`https://www.linkedin.com/jobs/view/<id>/`. Så forsvinder alle tre fejlkilder på én
gang: titler med `&` bryder ikke noget, almindelige titler rammer ikke et tilfældigt
firma, og der er ingen risiko for at læse et naboopslag.

**Titelsøgningen ovenfor er stadig vejen, når man kun har en titel og et firmanavn**,
for eksempel når et gammelt søgelink skal løses op. Kontrollen med sidetitlen gælder
begge veje.

**Lokationen skal sættes eksplicit.** `&geoId=90009617` giver "København og omegn".
Uden den stod der "Danmark" ved kørslen 26-11, selv med login, og så er afstandsfiltret
reelt slået fra. Kontrollér alligevel, at der står "København og omegn" øverst.

**Står der stadig ikke et match, så skriv `ikke fundet` og lad søgelinket stå.**
Opslaget er formentlig lukket. Gæt aldrig på et naboopslag: PwC Danmark havde et
aktivt opslag om samme emne med en anden overskrift, og det er et andet job.

**Tjek altid, at sidens titel matcher den stilling, du ville læse.** Rammer
søgningen noget andet, så er resultatet værdiløst. To slags titler driller:

- Titler med `&` bryder den citerede søgning. Coops *BI & Automation Analyst*
  gav et studiejob hos et andet firma.
- Meget almindelige titler rammer tilfældigt. *Category Manager* alene er for
  bredt — skriv firmanavnet med.

For dem må annoncen findes manuelt.

Når teksten er læst: flyt stillingen op eller ned, og skriv i "Hvorfor", **hvad
der stod i teksten** — ikke hvad titlen antydede.

### Trin 2 køres med fetch, ikke med en navigation pr. job

**Ændret 02-12-2026. Dette rører ikke søgningen.** Trin 1 er stadig de tre booleske strenge,
hentet med direkte navigation og pagineret med `&start=` i spring af 25. Det, der ændres, er
trin 2: at læse hver overlevers annoncetekst og hente arbejdsgiverens link.

**Hent annoncen med `fetch` fra en fane, der allerede står på linkedin.com:**

```
fetch('/jobs/view/<id>/')
```

| | Hvor |
|---|---|
| Annonceteksten | efter `data-testid="expandable-text-box"` |
| Arbejdsgiverens eget link | i `safety/go/?url=` |

**Parse med `DOMParser`, aldrig `innerHTML`.** En annoncetekst er fremmed indhold, og
`innerHTML` eksekverer, hvad der står i den.

| | I dag | Med fetch |
|---|---|---|
| Sideskift for 90 annoncer | ~90 | **0** |

**Og det er mere end hastighed.** Navigation er det, der rydder `localStorage`,
`sessionStorage`, `window.name` og alle JavaScript-variabler. Det kostede en hel kørsel af
`supply chain` på 368 kort den 30-11-2026. Med `fetch` sker der ikke et sideskift, så
opsamlingen overlever. Målt 01-12-2026: 90 annoncer læst uden én navigation.

### Hvorfor trin 2 ikke må springes over

Målt 25-11-2026: **37 annoncer blev læst, og 17 af dem skiftede vurdering.** Titlen
var retvisende i godt halvdelen af tilfældene.

Femten faldt helt til NEJ, og næsten alle faldt på noget, der kun stod i brødteksten:

| Stilling | Titlen lovede | Teksten sagde |
|---|---|---|
| Technical Consultant, Inact | process mining for forsyningskæder | "Bygge kundens datagrundlag i **SQL**" som kerneopgave |
| Specialist, Dynamics 365 FSCM, Arineo | supply chain-modulet i et ERP | **minimum 6 års** erfaring med D365 FSCM specifikt |
| Corporate Manager, Trading Excellence, Nomeco | excellence i en forsyningsvirksomhed | markedsanalyse og importvolumen — **kommerciel handel** |
| Value Stream Manager, Radiometer | Lean og value stream i medico | **25 operatører** på gulvet, daglige produktionsmøder, SMED |
| Technical Workstream Lead, Ambu | processejerskab i en ERP-transformation | "end-to-end **technical** owner", arkitekturrisici |
| Senior Consultant, Inverto (BCG) | konsulenthus ejet af BCG | **2-4 års erfaring** — under niveau |
| Enterprise Architect, HCLTech | supply chain og ERP for en detailkoncern | enterprise architecture-principper. Ren arkitektrolle |
| Manager Enterprise Solutions, BCG Platinion | systemimplementering i konsulenthus | **SAP S/4HANA-migrering** og arkitektur |

Og den anden vej: Forsvarets *Chef for SAP-forretningsspecialister* så ud som en
IT-chefrolle og viste sig at være interne forretningskonsulenter på Danmarks største
lagerløsning. Den rykkede fra MÅSKE til SØG.

**Ingen af delene kunne ses på titlen.**

### Pas på næsten enslydende titler hos samme firma

Et firma midt i en stor transformation slår flere beslægtede stillinger op på én gang,
og kun én af dem passer. Ambu havde fem:

| Stilling | Udfald | Hvorfor |
|---|---|---|
| Global Business Owner, Global **Supply Chain** | **SØG** | leder forsyningskæden gennem transformationen, forretningssiden |
| Global Process Owner, **Requirement to Inventory** | **SØG** | distributionsstrategi, lagerstyring, 3PL |
| Global Business Owner, Global **Procurement** | MÅSKE | søger "an experienced procurement leader" |
| Global Process Owner, **Procure to Pay** | MÅSKE | spænder ind i fakturering og betaling |
| **Technical** Workstream Lead | NEJ | teknisk ejerskab og arkitektur |
| **Category Manager** | NEJ | indkøb af mekaniske komponenter |

**Læs dem alle, og vælg.** At springe til den første, der ser rigtig ud, er den dyreste
fejl i hele screeningen.

---

## Dette er målt på LinkedIn 25-11-2026

| | Gæsteruten | Logget ind |
|---|---|---|
| Jobkort hentet | 150 | **396** |
| Sider | infinite scroll uden sidetal | **16 à 25** |
| `&start=` | ignoreres, HTTP 429 | **virker** |
| Lokation | skal sættes manuelt, ellers USA | **sættes selv** |
| Antal opgivet | 669 | "99 + resultater" |

- **LinkedIn bidrager med flest unikke fund af de tre portaler.** Tretten af 30
  SØG fandtes hverken på Jobindex eller Jobnet.
- **Relevansen kollapser ved `start=200`.** Fra side 9 og frem er listen praktisk
  talt kun praktikpladser, studiejob, butikskoordinatorer, chauffører og
  shipbrokere. Kør dem alligevel — fire fund kom derfra.
- **Dubletter kommer fra listen selv, ikke fra bureauer.** På gæsteruten var 26 af
  150 kort gentagelser af samme blok.
- **LinkedIn rydder localStorage mellem navigationer.** Opsamlede data skal
  returneres undervejs, ikke gemmes i browseren til sidst.
- **Annoncelinks fra LinkedIn virker.** Hvor Jobindex' annoncørlinks flere gange
  pegede på et forkert job eller en tom formular, førte LinkedIns links til det
  rigtige opslag.

### Gæsteruten — kun som nødløsning

Uden login: `linkedin.com/jobs/search?keywords=...&location=Copenhagen%2C+Capital+Region%2C+Denmark`

Tre målte begrænsninger:

1. **Loftet er 80 til 150 jobkort ud af 669.** Det flytter sig mellem forsøg efter
   LinkedIns rate limiting, og der skal pauses 40-45 sekunder for at komme videre.
2. **`&start=` virker ikke.** LinkedIn skriver `start=75` om til `start=0` og
   svarer HTTP 429.
3. **Lokationsparameteren er obligatorisk dér.** Uden den defaulter søgningen til
   USA med 11.000+ job.

Trin 2 kan godt lade sig gøre på gæsteruten — `dk.linkedin.com/jobs/view/<slug>`
leverer hele teksten uden login — men kun én side ad gangen, fordi `dk.` og `www.`
er forskellige origins, og et forsøg på at hente flere i ét kald udløser en
omdirigering til loginsiden.

---

## Efter kørslen

Resultatet går ind i det samlede regneark, ikke i en fil per portal. Formatet står i
`output-og-batch.md`, kolonnerne i SKILL.md.

**Arbejdsgiverens eget link ligger i ansøgningsknappen.** Knappen er et `<a>` gennem
`linkedin.com/safety/go/?url=`. Parameteren `url` er arbejdsgiverens eget opslag, og den
kan læses uden at klikke. Det gør tjekket hos arbejdsgiveren langt hurtigere end at gætte
en karriere-URL. Målt 30-11-2026.

Står der "Svar administreret uden for LinkedIn", kommer linket først frem efter et klik på
Ansøg. Klik kun for at læse adressen, aldrig for at sende noget.

**Samme job ligger tit under to id'er.** Set 30-11-2026: MQ-9B (4489131265 og 4489126289),
FMI KAMA (4494689425 og 4494695202), FMI Operationalisering (4495854349 og 4495849467),
Maersk STC (4493882387 og 4495814172). Afduplikér på firma plus titel, ikke kun på id.

---

## Hvis noget driller

**Listen er tom, eller der er ingen annoncerude.** Prøv et bredere vindue og
genindlæs. Bredden er sjældent problemet: 800 px virkede 26-11-2026.

**Der kommer ikke flere kort, selvom du ruller.** Rul et stykke op og ned igen —
virtualiseringen skal have et skub. Sker der stadig intet to gange i træk, er du
ved bunden af den side.

**Højre rude skifter ikke, når du klikker et kort.** Det er den forventede
opførsel for programmatiske klik på kortene. Du behøver ikke klikke: læs job-id'et
fra kortets `componentkey` og hent annoncen på `/jobs/view/<id>/`.

**Søgningen viser job i hele landet eller i udlandet.** Lokationen er ikke sat.
Læg `&geoId=90009617` i adressen, og kontrollér bagefter, at der står "København og
omegn" øverst på siden.

**Claude mister overblikket.** Del det op: hent hele listen først og skriv
titelscreeningen, og tag derefter trin 2 i hold på 20 kandidater.

**Alt, der blev gemt undervejs, er væk efter et sideskift.** Se reglen under Søgningen:
bliv på samme side, og skift ord i søgefeltet.

**En søgning giver 800 til 1.000 kort på et ord, der burde give få.** Anførselstegnene
virker ikke mere. Det er forventet, og loftet per ord er svaret, ikke en snævrere frase.

## Målt 05-12-2026

**`sessionStorage` bliver ryddet ved navigation på LinkedIn.** Det stod der i forvejen, og det
holder. Jeg konkluderede undervejs det modsatte, fordi en læsning svarede
`[BLOCKED: Sensitive key]`. **Det er en redaktionsmarkering fra et sikkerhedsfilter, ikke en
værdi.** Kontrollen bagefter viste `pksrc: null` og `jobrows` tom. En markering, der betyder
"her var en nøgle", er ikke et bevis på, at indholdet overlevede. Dokumentet havde ret, og min
måling var en fejllæsning af et filter.

**Konsekvens for høsten:** hver side på 25 job koster to kald, et `navigate` og et
`javascript_tool`, hvor parseren sendes med hver gang. `browser_batch` kan ikke bruges, fordi
den afkorter hvert punkts output og dermed taber rækker. Regn med cirka 40 kald for to
booleske strenge.

**Kortene optræder to gange i DOM'en.** 50 elementer, 25 unikke job. Job-id står i
`componentkey="job-card-component-ref-<id>"`, og der er ingen `<a>`-links i kortene.
