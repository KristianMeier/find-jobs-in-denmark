# The Hub, mekanik

**Version: The Hub v1 · 05-12-2026. Udkast.**

Versionen skrives i versionsfanen i regnearket, ikke som første linje i en resultatfil.

**Filen er skrevet i en anden session end den, der bygger pluginnet.** Alt herunder er målt i
én forsøgskørsel på thehub.io den 05-12-2026. Det er en første måling, ikke et facit.

**Efterprøvet 05-12-2026 kl. 20.30 i den indbyggede browser.** Seks tal reproducerede præcist:
380 job i DK, `backenddeveloper` 41, `fullstackdeveloper` 32, `engineer` 72, forkert
parameternavn gav 380, og komma mellem roller gav 0. Målingerne holder.

The Hub er lille: 380 job i hele Danmark. Derfor hentes alt, og der sorteres lokalt. Portalen
har et rollefilter, og det er det, der søges på. Søgefeltet er upålideligt.

**The Hub bliver forældet hurtigt.** 380 job i hele landet betyder, at listen skifter meget fra
uge til uge. Portalen hører i en jævnlig kørsel, ikke i en engangsmåling.

Kun søgedelen her er portalspecifik. Vurderingen står i `vurdering.md` og i profilen. Hvilke
roller der køres, står i `maaling.json`.

---

## SØGEDELEN

### Ingen tal i denne fil er et facit

Antallet af job, sider og hits er målt den 05-12-2026 og ændrer sig. Læs `total` i hvert svar,
og stol på det.

### Sådan henter du en liste

Der er ingen login. Åbn siden i browseren, og hent derefter med `fetch` fra siden:

```
https://thehub.io/jobs?countryCode=DK
```

```js
const j = await fetch('/api/v2/jobs?countryCode=DK&roles=backenddeveloper&limit=100&page=1')
  .then(r => r.json());
```

Svaret har `total`, `pages`, `limit`, `page` og `docs`. **Hent alle sider, og tjek, at antallet
af hentede job er lig `total`.** Det er The Hubs `hitcount`.

`limit=100` virker. Større værdier er ikke målt. Uden `limit` kommer der 15 job pr. side.

### Parametre, der virker

| Parameter | Eksempel | Målt |
|---|---|---|
| `countryCode` | `DK` | 380 job |
| `roles` | `backenddeveloper` | 41 job |
| `roles` gentaget | `roles=backenddeveloper&roles=frontenddeveloper` | 47 job, en ELLER-søgning |
| `positionTypes` | id for Full-time | 303 job |
| `paid` | `true` | 349 job |
| `sorting` | `newJobs` | Nyeste først |
| `search` | `developer` | Se søgefeltet nedenfor |
| `limit` og `page` | `limit=100&page=2` | Fire sider for hele Danmark |

### Tre fælder, der fejler uden fejlmeddelelse

**Kontrollen er altid den samme: `total` skal ændre sig, når filtret ændrer sig.**

| Fælde | Hvad der sker |
|---|---|
| **Forkert parameternavn** | Bliver ignoreret. `jobRoles=backenddeveloper` gav alle 380 job. Det ligner et resultat |
| **Komma mellem roller** | `roles=backenddeveloper,frontenddeveloper` gav 0 |
| **Ingen `countryCode`** | `search=developer` gav 5 job i stedet for 38 |

### Roller

Rollen skrives som en nøgle uden mellemrum. Disse er set i svar fra portalen:

`analyst` · `backenddeveloper` · `businessdevelopment` · `cxo` · `datascience` · `devops` ·
`engineer` · `finance` · `frontenddeveloper` · `fullstackdeveloper` · `legal` · `marketing` ·
`mobiledevelopment` · `operations` · `other` · `productmanagement` · `projectmanagement` ·
`qualityassurance` · `sales` · `uxuidesigner`

Portalen viser 24 roller. Nøglerne for Customer Service, Customer Success, Design og HR er ikke
set. Gæt dem ikke: et forkert navn giver bare alle job.

**Ét kald pr. rolle.** Rollerne kan slås sammen i ét kald, men så kan ingen se, hvilken rolle
der fandt jobbet. Alle otte udviklerroller i ét kald er ikke målt, kun to.

### Søgefeltet

**Brug det ikke som hovedvej.** Det matcher en delstreng i titel og annoncetekst.

| Søgning | Hits | Hvad det viser |
|---|---|---|
| `developer` | 38 | Kun 9 har ordet i titlen |
| `software developer` | 1 | Flere ord er én eksakt frase |
| `developer engineer` | 0 | Ingen OG-søgning på tværs af ord |
| `developer OR engineer` | 0 | Ingen boolesk søgning |
| `"software developer"` | 0 | Anførselstegn læses som tegn |
| `rust` | 114 | Kun 1 har ordet i titlen |
| `AI` | 351 | Rammer 351 af 380 job |
| `programmør` | 0 | |

Mellemrum før og efter bliver fjernet: ` AI ` gav det samme som `AI`.

### Jobkortet er tyndt

Et job i en liste har `id`, `key`, `title`, `company` (`name`, `website`, `numberOfEmployees`,
`founded`), `location` (`address`, `locality`, `country`), `isRemote`, `jobPositionTypes` og
`views`.

**Der er ingen dato, ingen roller og ingen tekst på kortet.** Alt, vurderingen skal bruge, ligger
i detaljekaldet.

### Sådan læser du ét job

```
/api/jobs/<id>          → svaret har doc
https://thehub.io/jobs/<id>     ← annoncens adresse
```

| Felt i `doc` | Indhold |
|---|---|
| `description` | Annonceteksten som HTML |
| `publishedAt` | Indrykket. **Manglede på 10 af 141.** Brug så `approvedAt`, og skriv det i Note |
| `expirationDate` | Portalens udløb. Ikke en frist, se nedenfor |
| `scraped` | `true`, hvis The Hub har hentet annoncen fra firmaets eget system |
| `link` | Firmaets eget link, når det findes |
| `status` | `ACTIVE` på alle 141 |
| `jobRoles`, `jobPositionTypes` | Lister af id'er, ikke navne |
| `salary`, `equity` | `competitive`, `unpaid`, `monthly_range`, `hourly_rate` og `undisclosed`, `negotiated`, `percentage` |
| `questions` | Spørgsmål i The Hubs egen ansøgningsformular |

**Detaljekaldet er den billigste annoncetekst af alle fire portaler.** Målt 05-12-2026: 2.500 til
5.600 tegn i ét JSON-kald, uden iframe, uden navigation og uden at skulle finde firmaets side
først. Sammenlign med `annoncen-aaben.md`, hvor Jobindex kræver `/jobannonce/`, LinkedIn kræver
en iframe og Jobnet kræver kortets eget link.

**Id'er oversættes på siden.** `window.__NUXT__.state.meta.job.jobRoles` og `.positionTypes` er
lister med `id` og `label`.

| Jobtype | id |
|---|---|
| Full-time | `5b8e46b3853f039706b6ea70` |
| Part-time | `5b8e46b3853f039706b6ea71` |
| Student | `5b8e46b3853f039706b6ea72` |
| Internship | `5b8e46b3853f039706b6ea73` |
| Cofounder | `5b8e46b3853f039706b6ea74` |
| Freelance | `5b8e46b3853f039706b6ea75` |
| Advisory board | `62e28180d8cca695ee60c98e` |

### Batches

Tre samtidige kald med 120 ms pause mellem hvert gav ingen fejl i 331 detaljekald fordelt på
tre omgange. Hårdere er ikke prøvet.

---

## Trin 4 på The Hub: link og frist

### To slags annoncer

| | `scraped` er `true` | `scraped` er `false` |
|---|---|---|
| Andel 05-12-2026 | 87 af 141 | 54 af 141 |
| Hvor kommer den fra | Firmaets eget rekrutteringssystem | Oprettet direkte på The Hub |
| `link` | Firmaets eget link | Tom på 49 af de 54 |
| `Link er portalens` | nej | ja, når `link` er tom |
| Hvor søges der | Hos firmaet | På The Hub, og det kræver login |
| `expirationDate` | Pladsholder. 75 af 87 havde 2027-06-05 | Opslagets udløb, typisk en måned efter indrykning |

**Firmaets link kommer gratis for de fleste.** Det sparer den søgning, de andre portaler kræver.
Linket skal stadig åbnes og tjekkes efter `annoncen-aaben.md`.

**Forholdet 87 mod 54 er ikke efterprøvet.** Kontrolkørslen 05-12-2026 kl. 20.35 tog seks
fullstack-job, og kun ét af seks var `scraped=true` med et link. Seks er for få til at modsige
141, men tallet skal måles igen, før der planlægges efter det. Antag ikke, at firmalinket er
gratis for de fleste, før det er bekræftet.

**Fjern sporingsparametre.** 19 firmalinks havde `lever-origin`, `lever-source` eller
`utm_source`. Brug adressen uden det, der står efter spørgsmålstegnet.

### `expirationDate` er aldrig en frist

**Skriv den i Note som portalens dato, og lad Frist stå tom, til fristen er fundet i teksten.**
For de hentede annoncer er datoen en pladsholder et halvt år ude. For de andre er det dagen,
opslaget forsvinder fra The Hub.

---

## Dette er målt på The Hub 05-12-2026

### Roller mod søgeord

| Vej | Fandt | Heraf udviklerstillinger |
|---|---|---|
| Otte udviklerroller | 105 job | 62 af 62 |
| `developer`, `software engineer`, `udvikler` | 95 job | 44 af 62 |
| Titelfilter på alle 380 job | 5 job uden for rollerne | 0 |
| 11 AI-ord og et AI-titelfilter | 49 job uden for alt det andet | 0 |

Tallene pr. rolle skrives i `maaling.json` ved første kørsel og gælder den profil, de blev målt på.

**Fire tal i forsøgskørslen hænger ikke indbyrdes sammen**, og det skal den næste læser vide:
141 detaljekald, 147 vurderede job, 105 unikke fra roller og 110 fra roller plus titelfilter.
Det er formentlig fire forskellige mængder, men det står ikke hvilke. Afklar det ved den anden
kørsel i stedet for at regne videre på dem.

### Sted

`countryCode` er det eneste pålidelige stedfilter. Danmark rummede 271 job i Copenhagen, 38 i
Aarhus, 15 i Herlev, 14 uden by og enkelte i Stockholm, Barcelona, Helsinki, Paris og Oslo.
Sorter lokalt på `location.locality` og `location.address`.

`location=Copenhagen` gav 313 job. Det er ikke undersøgt, hvad den matcher. Brug den ikke.

### Andet værd at vide

- **Jobkortet har ingen roller.** Hvilken rolle et job har, ved du kun, fordi du hentede det
  med den rolle, eller fra detaljekaldet.
- **Et job har ofte to eller tre roller.** De otte udviklerroller gav 202 hits og 105 unikke job.
- **Listen var stabil.** Alle 141 job fra kl. 14:49 var der stadig kl. 15:27.

---

## Hvis noget driller

### Faldbakken

`/api/v2/jobs` og `/api/jobs/<id>` er portalens egne interne kald. De er udokumenterede og kan
ændres uden varsel, som `var Stash` på Jobindex.

**Mangler `total`, eller giver et kald nul job, så er det ikke nul job.** Åbn
`https://thehub.io/jobs?countryCode=DK` i browseren, vælg rollen i filtret, og læs siden. Skriv
i afleveringen, at faldbakken blev brugt.

### Browseren

Researchen blev lavet i den indbyggede browser og kørslen i Claude in Chrome. De samme kald gav
de samme svar begge steder. Hentning fra skallen er ikke prøvet.

**Claude in Chrome kapper store svar.** Tre ting er målt:

| Grænse | Hvad der sker |
|---|---|
| Svar over 50 KB | Resten bliver skåret væk |
| Lister over 100 elementer | Resten bliver skåret væk |
| Strenge, der ligner forespørgselsparametre | Erstattes af en markering. Det ramte links med `?a=b&c=d` |
| Et id på 24 tegn, der står alene | Erstattes af en markering. Som del af en adresse kom det igennem |

Hent derfor i bidder, og returnér korte linjer i stedet for store objekter. Om den indbyggede
browser har de samme grænser, er ikke målt.

**Tilføjet 05-12-2026: den indbyggede browser kapper omkring 1.000 tegn pr. svar.** Målt i
samme session. Returnér derfor højst tre til fire job pr. kald, uanset browser.

### Det, der ikke er målt

- Alle otte roller i ét kald
- `limit` over 100
- Hvad `location=` matcher
- Nøglerne for de fire roller, der ikke er set
- Om listen ændrer sig mellem to dage
- Om `scraped` virkelig er sandt for 87 af 141
