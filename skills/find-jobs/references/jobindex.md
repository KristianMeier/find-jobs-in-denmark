# Jobindex, mekanik

**Version: Jobindex v5 · 26-11-2026.**

Versionen skrives i versionsfanen i regnearket, ikke som første linje i en resultatfil.
Uden den kan ingen se, hvilke regler et resultat er lavet efter. Den 26-11-2026 kørte to
sessioner side om side, hvor den ene brugte forrige version, og det blev først opdaget,
da de to ark viste forskellige job. Fejlen er usynlig, fordi resultatet ser rigtigt ud.


Én samlet søgning med alle profilens ord i `q=`, hentet via `var Stash`. Antallet af annoncer og
sider skifter fra gang til gang, og du finder det selv, som beskrevet nedenfor. Vurderingen står i `vurdering.md` og i
profilen. Søgeordene står i profilen, ikke her.

---

## Hvorfor én streng

**Jobindex' `q=` er en ELLER-søgning.** Alle profilens ord sættes i den samme streng, adskilt af
mellemrum, og søgningen køres én gang. Det er ikke en genvej, det er den rigtige metode.

Målt 01-12-2026, samme dag, samme filtre:

| Metode | Annoncer | Sidehentninger |
|---|---|---|
| Én streng med alle 47 ord | 600 | 30 |
| 47 enkeltsøgninger, slået sammen | 600 | ca. 130 |
| Annoncer kun den ene metode fandt | **0** | |

De to sæt var identiske, id for id. Enkeltsøgninger giver altså fire gange så mange opslag for
nul ekstra dækning.

**Jobnet kan ikke det samme.** Målt samme dag gav `logistik supplier` på Jobnet 3 stillinger,
mod 111 og 114 hver for sig. Jobnets felt er en OG-søgning, så dér er ét ord ad gangen den
eneste vej. LinkedIn ligeså. Det er derfor, kun denne fil har én streng.

**Konsekvensen for `Fundet af`:** med én streng kan man ikke se, hvilket ord der fandt et job.
Skriv `Jobindex` uden ord. Skal listen justeres på tal, så kør en særskilt målekørsel ord for
ord; den tager halvandet minut og hører ikke til i en almindelig kørsel.

---

## SØGEDELEN

### Sådan laver du side-URL'erne


**Søgeordene står i profilen, ikke her.** Jobindex tager imod mange ord i ét `q=`-felt, adskilt
af plus. Flerordsfraser i anførselstegn. Byg strengen af alle ord fra spor A og spor B.

Der er **kun ét tal, der ændrer sig**: `page=`.

Side 1, ingen page-parameter:

```
https://www.jobindex.dk/jobsoegning?address=<brugerens+by+eller+postnummer>&employment_type=1&employment_type=2&radius=50&workinghours_type=1&q=<ordene>
```

Side 2 og frem, indsæt `page=N&` efter `employment_type=2&`:

```
https://www.jobindex.dk/jobsoegning?address=...&employment_type=2&page=N&radius=50&workinghours_type=1&q=<ordene>
```

Adresse og radius kommer fra CVet, trin 0. De står her og ikke i SKILL.md, fordi de
er en del af Jobindex' URL-format.

### Portalen har det samme API som it-jobbank

**Målt 11-12-2026.** Jobindex kører samme platform som Computerworld it-jobbank, og den har det
samme interne kald:

```js
const j = await fetch('/api/jobsearch/v3/?' + parametre + '&page=1',
                      {credentials:'same-origin'}).then(r => r.json());
```

Svaret har `hitcount`, `total_pages`, `page_size` og `results`. Det tager alle parametrene fra
side-URL'en: `address`, `radius`, `employment_type`, `workinghours_type`, `q` og `page`.

**Siden skal være åben først.** Kaldet skal køres fra en fane, der allerede står på
jobindex.dk, som på The Hub og it-jobbank.

**Hvad det er godt til:** at måle. `hitcount` kommer i ét kald, så en måling af et søgeord eller
et filter tager sekunder i stedet for en sidehentning. Hele ordmålingen 11-12-2026 blev lavet
sådan.

**Tallet står ikke i sidens HTML.** Det skrives ind af JavaScript, så en `fetch` af selve
side-URL'en og et regulært udtryk efter "jobannoncer" giver ingenting. Det blev prøvet først og
gav 200 OK uden tal. Brug API'et eller den synlige side, ikke HTML-kilden.

**Det er portalens eget udokumenterede kald.** Samme forbehold som på The Hub og it-jobbank: det
kan ændres uden varsel. Giver det nul eller mangler `hitcount`, så er det ikke nul job. Fald
tilbage til den synlige side nedenfor.

### Sådan finder du antallet af sider

Antallet af sider er ikke fast. Det ændrer sig, hver gang søgningen køres.
**Antag aldrig et bestemt antal.**

Åbn side 1. Øverst på resultatsiden står antallet af jobannoncer, der matcher
søgningen. Divider med 20 og rund op. Det er antallet af sider.

> 544 annoncer ÷ 20 = 27,2, altså 28 sider · 432 annoncer ÷ 20 = 21,6, altså 22 sider

Sig det, før du begynder: "Søgningen giver N annoncer, altså M sider. Jeg
kører batch 1 nu."

### Sådan læser du en side

1. Åbn side-URL'en.
2. Der er 20 jobkort per side med titel, firma, sted, afstand i km,
   indrykningsdato og et tekstuddrag.
3. Vurdér hvert jobkort efter analysedelen nedenfor.
4. For SØG og MÅSKE: tag linket fra jobkortets titel eller fra "Se jobbet".

**Åbn ikke de enkelte annoncer.** Tekstuddraget på resultatsiden er nok til en
screening. At åbne hver enkelt annonce tager timer.

### Batches

**Kør alle sider. Hver gang.** Hold ikke op, fordi udbyttet falder på de
senere sider. Det er mig, der afgør, hvad der er brugbart.

Tag fem sider ad gangen — batch 1 er side 1-5, batch 2 er side 6-10, og så
videre, til du har været på sidste side. Den sidste batch kan være kortere
end fem.

### Dette er målt på Jobindex

- **Jobkortene ligger i sidens eget JSON-objekt.** Målt 26-11-2026: find
  `var Stash = {...}` i HTML'en, og læs
  `storeData.searchResponse` under nøglen `jobsearch/result_app/list`, ikke `jobsearch/result_app`. Den har
  `hitcount` (facit), `total_pages` og `results[].html` med ét jobkort per element.
  Alle 22 sider og 423 annoncer blev hentet på få sekunder i stedet for side for side.

  **Kontrollér, at antallet af hentede kort er lig med `hitcount`.** Facit ligger i
  samme svar, så optællingen kan kontrolleres uden en ekstra kilde.

  **Faldbakke, og den er ikke valgfri.** `var Stash` er Jobindex' interne struktur.
  Den er udokumenteret og kan ændres uden varsel, og fejlen vil være nul kort, ikke
  en fejlmeddelelse. Giver den nul kort, eller mangler `hitcount`, så skift til at
  åbne siderne i browseren én ad gangen, og **skriv i afleveringen, at faldbakken
  blev brugt.** Uden den linje er det en opgradering, der en dag holder op med at
  virke i stilhed.

  Den gamle påstand her lød, at Jobindex ikke leverer jobkortene til baggrundskald.
  Den byggede formentlig på, at det almindelige HTML-udtræk giver nul kort. Nul
  resultater betyder ikke, at det er umuligt. Det betyder som regel, at man leder
  det forkerte sted.
- `indkøb`, `indkøber` og `sourcing` blev fjernet fra søgestrengen 25-11-2026 under et
  præcisionsmål. Det mål er omgjort: søgeord beskæres aldrig, de måles. Ordene er tilbage.
  Målt: de tre ord kostede 112 ekstra annoncer og seks ekstra sider, og fjernelsen
  mistede ét enkelt fund — en MÅSKE, der i forvejen var transformation i et andet
  fag. `procurement` er beholdt, fordi den fandt et SØG, ingen andre ord fandt.

---

## Hvis noget driller

**Claude kan ikke åbne Jobindex.** Åbn siden selv i browseren først, og lad Claude læse den
derfra. Jobindex afviser automatiserede opslag, men din egen browsersession er noget andet.

**Søgesiden er tom, selvom der er job.** Tjek at hele `q=`-strengen er kommet med. Et `&` midt i
et søgeord, fx `s&op`, afkorter URL'en og giver nul resultater uden en fejlmeddelelse.

**Claude mister overblikket.** Kør tre sider per batch i stedet for fem. Antallet af sider er
stadig det samme, alle skal køres.

**Vurderingerne bliver slappe hen mod slutningen.** Læs profilens hårde fravalg igen, før hver
batch, og skriv de tre eller fire, der er i spil, ud for dig selv. Det er billigere end at
opdage et slapt NEJ to uger senere.

**`JSON.parse` fejler på Stash-strengen.** At klippe ved `</script>` og parse resten virker
ikke: der kommer mere kode efter objektet. Tæl klammer fra den åbnende `{` til den, der
lukker objektet, og parse kun det stykke. Målt 30-11-2026.

**Feltet `company` i Stash er ikke altid annoncøren.** h1720375 stod som "Eltronic A/S",
men annoncen og arbejdsgiversiden er Dynatest A/S, et selskab i Eltronic Group. Læs firmaet
i annoncen, ikke i Stash, når det skal i arket.

**Nogle annoncer findes kun på Jobindex.** FOSS h1716598 og AP Pension h1720330 havde intet
opslag hos arbejdsgiveren den 30-11-2026. Så er der intet at tjekke, og status er IKKE
AFGJORT med den grund. Gæt aldrig en URL hos arbejdsgiveren.

**Én samlet søgestreng, ikke ét ord ad gangen.** Se afsnittet "Hvorfor én streng" øverst.
