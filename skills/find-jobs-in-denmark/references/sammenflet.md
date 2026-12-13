# Sammenfletning

Læses i trin 2 og trin 5 i SKILL.md. Her står, hvordan de fire portalers fund bliver til ét
ark, og hvilken version der overlever, når samme job findes to eller flere steder.

**Underoverskrifternes numre nedenfor er filens egne og følger ikke SKILL.md.** De blev skrevet,
da processen havde en anden rækkefølge, og de blev ved med at drive fra hinanden. SKILL.md ejer
trinnene. Læs numrene her som en rækkefølge inden for sammenfletningen, ikke som trin.

### Trin 2 — find dubletterne

**Dubletkontrollen nøgles på job-id, ikke på firma og titel.** Kør den til sidst,
efter at alle LinkedIn-links er gjort direkte, så hver række har et id.

Firma og titel bruges kun til at finde *kandidater* til manuel kontrol. De må aldrig
afgøre noget alene. Målt 26-11-2026 på to kørsler af samme opgave: firma plus titel gav
37 fælles job, job-id gav 25. Forskellen var stavemåder.

| Den ene kørsel | Den anden | |
|---|---|---|
| Antalis | Antalis A/S | selskabsform |
| Coop Danmark | Coop i Danmark | |
| Inverto (BCG) | Inverto (A BCG Company) | |
| Haugen-Gruppen Denmark | Tomma Consulting | arbejdsgiver mod rekrutteringsbureau |

Samme fejl rammer inden for ét ark. Coloplast stod to gange, som
`Supply Chain Launch Manager` og `Supply Chain Launch Manager (global launch projects)`.
Et tjek på firma og titel fandt den ikke. Først da begge rækker havde et id, kunne den ses.

**Rækker uden job-id markeres**, så det er synligt, at de ikke er dubletkontrolleret.

### it-jobbanks id'er kan ikke bruges på tværs

**it-jobbank kører på Jobindex' platform og bruger også `h` foran id'et, men det er et andet
id.** Målt 06-12-2026: alle 161 `tid` fra it-jobbank gav 404 på `jobindex.dk/jobannonce/<tid>`.
Semler IT's Forward Deployed AI Engineer er `h1722239` på it-jobbank og `h1722318` på Jobindex.

**En fletning på id mellem de to portaler finder ingen dubletter og fejler ikke.** Den ser ud
til at virke. Flet derfor it-jobbank på titel og firma, og læs firmanavnelisten ovenfor først.

Samme nat kostede det næsten et job: Semler IT's annonce stod i joblisten under navnet **Semler
Gruppen**, og en fletning, der kræver at firmanavnet matcher, kaldte den ny. Den blev kun fanget,
fordi titlen var ens ord for ord. **Et firma, der ikke matcher, er en kandidat til manuel
kontrol, ikke et bevis på at jobbet er nyt.**

Når kandidater skal sammenlignes manuelt: sammenlign på indhold, ikke på tegn.

Navnene skrives forskelligt. Disse er set i praksis:

| Den ene portal | Den anden |
|---|---|
| `Forsvarsministeriets Materiel- og Indkøbsstyrelse` | `Forsvaret` |
| `ZEEKR极氪` | `Zeekr Europe` |
| `ReSound` | `GN Group` eller `GN Hearing` |
| `Career \| a JKS Company` | `Kohberg Bakery Group A/S` |
| `Tomma Consulting søger for Haugen-Gruppen` | `Haugen-Gruppen Denmark` |
| `Copenhagen Search Partners P/S søger for Puori` | `Puori ApS` |
| `Møller & Partners recruiting on behalf of Hisense` | `Hisense Nordics A/S` |
| `Semler IT` | `Semler Gruppen` |
| `Forsvarsministeriets Materiel- og Indkøbsstyrelse` | `Forsvaret` |
| `Recruit IT` | `CountMatters` |
| `Leadr ApS` | `Inmobile ApS` |

Tre mønstre at kende: rekrutteringsbureauer optræder som "X søger for Y";
koncerner optræder under flere brands; og Jobindex og LinkedIn sætter nogle gange
firmanavnet ind i titlen.

**Forvent få dubletter.** Målt på 776 job blev 695 kun fundet på én portal, og kun
2 på alle tre. Portalerne overlapper næsten ikke — det er derfor alle tre køres.
Finder du mange dubletter, har du sandsynligvis slået forskellige job sammen.

### Trin 3 — vælg hvilken version der overlever

Ved dubletter: **behold den med mest information, og flet felterne.**

Rangorden, når alt andet er lige:

0. **Den hentede `.md`-fil**, når der er én. Den rummer hele annoncen ordret og slår alle
   portalkilder. Efter 05-12-2026 er det normalkilden for alle job, se `hent-annoncer.md`.
1. **LinkedIn med annonceteksten læst i browseren.** Næstbedst: hele annoncen, men læst
   gennem et kald, der kan være klippet.
2. **Jobnet**, har både ansøgningsfrist og publiceringsdato.
3. **Jobindex**, har tekstuddrag og indrykningsdato.
4. **Et jobkort alene**, kun titel, firma, sted og alder i dage. Svagest, og det er aldrig nok
   til en vurdering.

### Trin 3b — et krav, du ikke opfylder, fjerner ikke jobbet

**Ændret 30-11-2026. Den gamle regel fjernede job fra arket, og den gjaldt indtil i dag.**

Viser annonceteksten et krav, kandidaten ikke opfylder, så bliver jobbet stående som **MÅSKE**
med kravet skrevet ordret i Hvorfor. Det er kandidaten, der afgør, om kravet er en stopklods.
Målet er flest mulige SØG og MÅSKE.

Skriv kravet, ikke din konklusion. "Kræver mindst 5 års erfaring med B2C-fragtfirmaer" er
brugbart. "Passer ikke til profilen" er ikke, for så kan vurderingen ikke efterprøves.

Den 30-11-2026 fjernede den gamle regel fire job, som den anden kørsel gav som MÅSKE:
HelloFresh Senior Logistics Manager, FOSS Process Excellence Specialist, KPMG Procurement
Advisory og Genmab Senior Manager Global Clinical Drug Supply. De fire er grunden til, at
reglen er lavet om.

**Tre ting fjerner stadig et job fra hovedlisten:**

1. **Udelukket arbejdsgiver.** Står firmaet i profilens liste, ryger jobbet i fanen over
   fjernede med grunden. Det er kandidatens eget valg, ikke en vurdering.
2. **Et hårdt fravalg i profilen**, som annonceteksten bekræfter. Et lagerjob er et lagerjob,
   også når titlen lød som noget andet.
3. **Annoncen er lukket.** Den får status ANNONCE LUKKET og bliver stående, så den ikke
   dukker op som nyt job i næste kørsel.

Alt andet bliver på listen. Er du i tvivl, så er det et MÅSKE.

**Rangordenen gælder stadig for felterne.** Den bedst rangerede kilde leverer teksten,
fristen og linket. Det er kun udfaldet, der ikke længere kan trækkes ned til NEJ af en læst
annonce.

### Trin 4 — byg Excel-arket

**Kolonnerne står i SKILL.md.** Denne fil definerede tidligere sin egen liste i en anden
rækkefølge, og den 30-11-2026 kostede det kolonnen "Tekst læst?", fordi SKILL.md ejer
outputtet og ikke havde den. Nu står listen ét sted. Sorteringen gør det også: frist først,
tomme frister nederst. Reglen "SØG først" er forældet.

Tre kolonner er værd at forstå, før arket bygges:

**"Tekst læst?" er den vigtigste nye kolonne.** Målt 25-11-2026: af 37 LinkedIn-job
hvor annoncen blev læst, skiftede 17 vurdering. Titlen tog altså fejl i næsten
halvdelen af tilfældene. Et NEJ på titlen alene og et NEJ efter læsning er ikke
lige meget værd, og jeg skal kunne sortere de usikre frem.

**Formatering:**
- Overskriftsrække med fed hvid tekst på mørkeblå bund
- Frys overskriftsrækken, og slå autofilter til
- Sortér på frist, tomme frister nederst, som SKILL.md foreskriver
  først, så de bedst oplyste ligger øverst
- Farvelæg Vurdering: grøn for SØG, gul for MÅSKE
- Farvelæg "Tekst læst?": grå for NEJ, så det er synligt hvad der er usikkert
- "Antal portaler" med fed grøn, når tallet er 2 eller 3
- Link-kolonnen klikbar
- Tekstombrydning på Stilling og Hvorfor, kolonnebredde så det kan læses

Gem som `alle-jobs-samlet.xlsx`.

### Trin 5 — rapportér

```
Jobindex:  X SØG, Y MÅSKE
Jobnet:    X SØG, Y MÅSKE
LinkedIn:  X SØG, Y MÅSKE
I alt før dubletter: N

Dubletter fjernet: M
Unikke job i arket: N-M

Fundet på flere portaler: K
Tekst læst: A af N

Top 10 SØG: [liste]
```

**Skriv de dubletter du fjernede** — job-id, stilling, firma og hvilke portaler. Så kan
jeg kontrollere, at du ikke har slået to forskellige job sammen.

**Skriv de job, der blev fjernet efter trin 3b** — job-id, stilling, firma og årsagen.

### Korte frister fremhæves

**Farvelæg Frist-kolonnen med en betinget formel, ikke med en fast baggrund.** Rød, når
fristen er inden for 7 dage fra i dag, orange inden for 14. Lægges farven fast den dag,
arket laves, er den forkert dagen efter.

**Og list job med frist inden for 7 dage øverst i rapporten, før Top 10.** Det er den
del, der virker. En farve i række 61 bliver scrollet forbi.

Målt 26-11-2026: tre Novo Nordisk-stillinger havde frist 27-11 og 29-11, altså inden for
en til tre dage, blandt 83 rækker. Hisense med frist 25-11 blev helt overset, fordi den
udløb mellem to kørsler. Kort frist er det, der koster gode job.

### Vigtigt

- **Opfind intet.** Mangler et felt, så lad cellen stå tom. Skriv ikke en dato
  eller frist, der ikke står nogen steder.
- **Slå ikke to job sammen, hvis du er i tvivl.** Behold begge og skriv "muligt
  dublet" i Hvorfor. Jeg afgør det selv.
- **Ændr ikke begrundelserne.** Kopiér dem som de står. Er der to begrundelser for
  samme job, så behold den, der bygger på læst annoncetekst.
- **Tjek linket mod stedet.** Portalen kan skrive "Roskilde 27 km", mens
  ansøgningslinket peger på Sverige. Står der noget andet i linket, så skriv det i
  Hvorfor.

---

---

## Firmanavne skrives forskelligt

`Coop Danmark A/S`, `Coop Danmark` og `Coop` er samme firma. Det samme gælder
rekrutteringsbureauer: `Career søger for Kohberg` og `Kohberg Bakery Group` er ét job, hvis
stillingen er den samme. Puori blev annonceret af Copenhagen Search Partners, og Haugen-Gruppen
af Tomma Consulting. Skriv slutkunden som firma og bureauet i noten.

## Det, der koster job

- **Opfind intet.** Mangler et felt, så lad cellen stå tom.
- **Slå ikke to job sammen, hvis du er i tvivl.** Behold begge og skriv "muligt dublet".
- **Ændr ikke begrundelserne.** Kopiér dem som de står.
- **Tjek linket mod stedet.** Portalen kan skrive "Roskilde 27 km", mens ansøgningslinket peger
  på Sverige.
