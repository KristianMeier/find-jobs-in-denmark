# Annoncen, firmalinket og fristen

Læses i trin 3 og trin 4 i SKILL.md. Tre ting står samme sted, hos arbejdsgiveren: firmaets
eget link, om annoncen stadig tager imod, og fristen.

**Ændret 05-12-2026. Reglerne her gælder stadig, men ruterne er blevet fallback.** Normalvejen
er `hent-annoncer.md`: hele bruttolisten hentes ned som `.md`-filer i trin 3, og de tre ting
læses af filen i trin 4. Browserruterne nedenfor bruges kun til de job, der står i
`_ikke-hentet.md`, eller hvis `uv` ikke virker på maskinen.

**Reglerne om hvad der er et gyldigt svar gælder uanset rute.** De står her, ikke i
`hent-annoncer.md`.

## Hvorfor det her trin findes

Den 28. november 2026 var **13 af 76** byggede ansøgninger til annoncer, der var lukket. To af
dem vidste vi var lukkede og byggede alligevel, fordi status stod ét sted og noten et andet.
Tjekket hører her, før der skrives et eneste ord, ikke bagefter.

## 1. Find firmaets eget link

**Listen skal indeholde linket hos arbejdsgiveren, ikke portalens link.** Portalen bruges til at
finde jobbet, aldrig som det endelige link.

Led efter firmaets eget domæne eller ATS:

`jobs.<firma>.com` · `careers.<firma>.com` · `*.myworkdayjobs.com` · `*.teamtailor.com` ·
greenhouse · workable · personio · emply · hr-manager · smartrecruiters · dvinci · reqruiting ·
jobmatchprofile · easycruit · icims

Et Jobindex-link på formen `/jobannonce/<id>` viderestiller tit direkte til arbejdsgiverens ATS.
Det er den hurtigste vej. Formen `/vis-job/<id>` giver kun et uddrag.

Findes der intet firmalink, skriv portalens og sæt feltet `Link er portalens`. Små firmaer uden
karriereside tager tit imod på mail, og så er der ikke noget link at finde. Det gælder blandt
andet byACRE, NBS Danmark og Haugen-Gruppen.

## 2. Afgør om den stadig tager imod

**Lukket på dansk:** "Modtager ikke længere ansøgninger" · "Annoncen er udløbet" ·
"Ansøgningsfristen er overskredet" · "Stillingen er besat"

**Lukket på engelsk:** "No longer accepting applications" · "This job is no longer available" ·
"the job you are trying to apply for is no longer available" · "This position has been filled"

**Desuden:** HTTP 410, og viderestilling til et arkivdomæne som jobindexarkiv.dk.

### En portal kan ikke afgøre det

LinkedIn viser **"Tager ikke imod ansøgninger på nuværende tidspunkt"** på både åbne og lukkede
opslag. Sætningen betyder, at LinkedIn ikke selv kan modtage ansøgningen, ikke at stillingen er
lukket. Volvo Trucks blev meldt åben på det grundlag og var lukket. Danfoss viste præcis samme
sætning og var også lukket, men det kunne ikke afgøres fra sætningen.

Markøren findes på begge sprog, uanset hvilket sprog annoncen er skrevet på, fordi portalens
sprog følger brugerens profil. brugerens LinkedIn er dansk, så en engelsk annonce hos et dansk
firma lukker med dansk tekst.

### En tom jobliste er ikke et bevis

Tæller listen sine opslag, kan den bruges: Arla 202, Genmab 171, Ambu 158, HelloFresh cirka 200.
Svarer den nul på alt, også på andre lande, er den ulæselig og ikke tom. `career.scangl.com` og
`careers.dhl.com` gør netop det, og et job blev fejlagtigt dømt lukket på det grundlag.

Virker arbejdsgiverens liste ikke, så prøv deres `sitemap.xml`. Det afgjorde både Ambu og Coop,
hvor søgesiderne er JavaScript-drevne og tomme for en simpel hentning.

### Når der ikke er nogen arbejdsgiverside at tjekke

Fire tilfælde, set 30-11-2026. Alle fire ender som **IKKE AFGJORT** med grunden skrevet i Note,
og jobbet bliver stående på listen med sin vurdering. Et job falder aldrig af listen, fordi
tjekket ikke kunne gennemføres.

**Easy Apply og "Svar administreret uden for LinkedIn".** Der er ingen arbejdsgiverside. Ved
Easy Apply er LinkedIn selv modtageren, og så er portalen den eneste kilde. Ved "administreret
uden for LinkedIn" ligger adressen i ansøgningsknappens `url`-parameter, se `linkedin.md`.

**Rekrutteringsbureauer.** Bureauets eget opslag tæller som arbejdsgiverens kilde, når bureauet
er den, der tager imod. Epicos opslag for Scan Global Logistics viste "Deadline Utgånget" og
afgjorde sagen. Skriv i Note, at kilden er bureauet og ikke firmaet.

**Siden renderer ikke opslaget.** Emendos link med `?jobid=` viser kun den generelle
karriereside. Det er hverken åbent eller lukket.

**Siden svarer med en fejl.** FOSS gav HTTP 500. En femhundrede er ikke et bevis for noget. En
HTTP 410 er derimod et bevis for lukket.

**En 404 er kun et bevis for lukket, når URL'en er rigtig.** Tilføjet 02-12-2026.
LinkedIn giver tit et Jobylon-link i formen `/applications/jobs/<id>/create/`, som svarer 404,
mens `/jobs/<id>/` virker og opslaget er åbent. **Prøv `/jobs/<id>/` først.** Svarer begge 404,
er jobbet lukket. Svarer kun den første, er jobbet åbent. En forkert 404 fjerner et job helt fra
arket, og det er den dyreste fejltype i processen, fordi ingen opdager den.

**Peger to portalopslag på samme req-id hos arbejdsgiveren, er status IKKE AFGJORT for
begge.** Tilføjet 02-12-2026. Set hos PFA 01-12-2026: to LinkedIn-opslag pegede på samme
req-id, og PFA's egen side svarede "kan ikke længere søges". Det kan betyde tre ting, og ét svar
kan ikke skelne mellem dem: stillingen er lukket, det ene opslag er forældet mens det andet er i
gang, eller arbejdsgiveren har slået to stillinger op under ét id. **Skriv begge job i arket med
status IKKE AFGJORT og lad personen tjekke.** Døm aldrig to job lukkede på ét svar.

**Annoncer, der kun findes på portalen.** FOSS h1716598 og AP Pension h1720330 havde intet
opslag hos arbejdsgiveren. Gæt aldrig en URL.

**Jobindex' `/c?t=<tid>` er vejen til arbejdsgiveren, når annoncen ikke har et andet link.**
Tilføjet 02-12-2026. Den viderestiller til arbejdsgiverens egen side eller til Jobindex'
`/jobannonce/`. Målt 01-12-2026: den virkede for alle seks job, der manglede et annoncørlink.

## 3. Læs fristen i annoncens tekst

**Fristen står tit i teksten og ikke i portalens felt.** Copenhagen Atomics lå på deres egen
jobliste med en aktiv ansøgningsknap, mens teksten sagde "Deadline: November 16, 2026", altså
overskredet. Ingen markørliste havde fanget den.

Omvendt fandt verifikationen den 28. november fire frister, der stod tomme i arket, ved at læse
arbejdsgiverens egen side: DSV 8. december, Region Hovedstaden 9. december, Coop 13. december og
nemlig.com 1. januar. Tre af dem var inden for to uger.

**Et tomt fristfelt betyder "ikke læst endnu", aldrig "løbende".**

**Læs linjen efter "Ansøgningsfrist:" med.** Tilføjet 02-12-2026. Datoen står tit på næste
linje og ikke efter kolon. En parser, der kun læser resten af samme linje, finder ingenting og
efterlader feltet tomt, hvilket betyder noget andet.

## 3b. Er portalteksten tom, så vurder på arbejdsgiverens tekst

**Tilføjet 02-12-2026. Vurder aldrig et job på titlen alene.**

Er portalens annoncetekst tom eller under cirka 400 tegn, er vurderingen fra trin 3 lavet på
titlen. Den skal laves om på arbejdsgiverens egen tekst, før jobbet står fast i arket.

Målt 01-12-2026: to job stod som MÅSKE på titlen og blev NEJ, da arbejdsgiverens tekst blev
læst. BASE's IT Business Analyst og KMD's implementering af WorkZone. Det går også den anden
vej: en tom portaltekst kan skjule et job, der passer bedre, end titlen lover.

## 4. Noter om kun CV ønskes

Beder annoncen kun om CV, er CV'et hele ansøgningen, og så skal det bygges anderledes. Sæt
feltet `Kun CV?`. Hos Coop BI & Automation Analyst lå kernekravet, Power BI, i en parentes
mellem Excel og PowerPoint, fordi CV'et var bygget som et planlægger-CV.

## Skriv det ned

Skriv i feltet `Annonce tjekket`: dato, klokkeslæt og kilde-URL. Et tjek, der er mere end syv
dage gammelt, tæller ikke. Et opslag kan lukke på en uge.

**Klokkeslettet er en del af tjekket, ikke noget man skriver bagefter.** Ændret 02-12-2026.
Returner `new Date().toISOString()` fra selve scriptet, sammen med status og kilde-URL, og skriv
det direkte i cellen.

**Skriv aldrig et interval for flere job.** Kørslen 01-12-2026 skrev et interval, fordi
tidspunktet ikke var gemt pr. job. Et tjek er enten fra et tidspunkt eller ikke lavet. Reglen
skal være mekanisk, ikke noget man skal huske, for det, man skal huske, bliver glemt hver gang.

---

## Målt 05-12-2026: sådan kommer du til annonceteksten på hver portal

**192 annoncer blev læst i kørslen for brugeren.** Hver portal kræver sin egen vej, og ingen af
dem er den, man gætter på først.

### The Hub: ét JSON-kald

`/api/jobs/<id>` giver hele teksten, 2.500 til 5.600 tegn. Billigst af alle fire. Se `thehub.md`.

### LinkedIn: iframe på samme origin

**`fetch('/jobs/view/<id>/')` giver 1,2 MB HTML uden annoncetekst**, fordi siden renderes i
browseren. Navigation virker, men koster to kald pr. job.

**En iframe på samme origin loader annoncen i ét sekund og kan læses direkte.** Det halverer
arbejdet, fordi mange job kan tages i ét kald:

```js
var f=document.createElement('iframe');
f.style.cssText='position:fixed;left:-9999px;width:1200px;height:1400px';
f.src='/jobs/view/'+id+'/';
document.body.appendChild(f);
// vent til f.contentDocument.body.innerText er over 1500 tegn
```

**Klik "See more" inde i iframen**, ellers mangler halvdelen: teksten voksede fra 5.418 til
8.183 tegn på et enkelt job.

**Ansøgningsknappen har ikke længere et `url`-parameter.** `linkedin.md` siger, at firmalinket
ligger i et `safety/go`-anker. Det gælder ikke mere. Knappen er en `<button>` med
`aria-label="Apply on company website"` og ingen href, og adressen hentes først ved klik.
**`safety/go`-ankre i annonceteksten fører vild:** Canonicals pegede på en side om diversity,
Cortis på deres dokumentation. Et klik kalder ikke `window.open`, så adressen kan ikke fanges
ved at overtage den.

### Jobindex: to niveauer, og kun det ene har kravene

| Adresse | Hvad den giver |
|---|---|
| `/vis-job/<id>` | **Uddrag på cirka 2.400 tegn uden krav.** Teaser og navigation |
| `/jobannonce/<id>` | **Hele annoncen, cirka 7.500 tegn.** Kan hentes med `fetch` uden slug |

**Fejler `fetch('/jobannonce/<id>')` med "Failed to fetch", viderestiller jobbet til et eksternt
ATS.** Det er ikke rate limiting. CORS blokerer den cross-origin viderestilling. For de job står
ATS-linket i stedet på `/vis-job/`-siden. Målt: 10 af 29 kunne hentes på Jobindex, 19 havde et
eksternt ATS.

**WebFetch kan ikke læse jobindex.dk.** Den svarer `ROBOTS_UNREACHABLE`. Brug browseren.

**`r`-id er robot-annoncer.** Jobindex' hitcount tælle dem ikke med: 105 `h`-id plus 40 `r`-id
gav 145 rækker, mens hitcount sagde 131. **Brug antallet af rækker som facit, ikke hitcount.**

### Jobnet: kortet rummer firmalinket

**Jobnet-kortet har arbejdsgiverens eget link direkte i et `<a>`.** 112 af 236 job havde det.
Det var det vigtigste fund i kørslen, for så er annonce-ID slet ikke nødvendigt.

**De øvrige kort har `/find-job/<uuid>`**, Jobnets egen annonceside, som giver hele teksten i en
iframe.

### Hvilke sider der ikke kan hentes maskinelt

`it-jobbank.dk`, `hr-on.com` og `career2.successfactors.eu` svarer `robots_disallowed` eller
`ROBOTS_UNREACHABLE`. Sæt **IKKE AFGJORT** og skriv linket, så personen selv kan åbne det.

---

## To fælder, der kostede otte job i kørslen 05-12-2026

### Afkortede URL'er giver forkerte svar

Firmalinkene blev skrevet ud afkortet til 76 tegn, og de afkortede blev hentet.
**Coach Solutions blev meldt "Sorry, this job has expired" fra en forkert side.** Med den fulde
URL er stillingen åben og kræver 5+ års erfaring.

Det er den fejl, afsnittet om 404 ovenfor advarer mod, bare fra en anden retning: ikke en forkert
URL, men en ufuldstændig. **Hent aldrig en URL, du har forkortet for at kunne vise den.**

### Matchning på titel alene smitter en status videre

Kravene blev koblet til rækkerne på normaliseret titel. Fordi `"senior ai engineer"` er et
præfiks af Daleas længere `"Senior AI Engineer (Full-Stack)"`, blev Daleas **lukkede** status
tildelt VENZO, Sumary, ADC Consulting og Festina Finance. Work Supplys 2022-opslag ramte
Deloittes `"Senior .NET-udvikler til A&A Technology"` på samme måde.

**Otte job blev fjernet på forkert grundlag.** Tre forsøg på at løse det med en længdeundtagelse
åbnede hullet igen fra den anden side hver gang.

**Reglen er: firmanavnet skal altid matche, uden undtagelser.** Normalisér firmanavnet ved at
fjerne `A/S`, `ApS`, `I/S`, `Ltd`, `GmbH` og lignende fra den rå streng, før tegn fjernes.
`A/S` bliver ellers til to løse bogstaver, som intet suffiksfilter fanger.
