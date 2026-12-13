# Jobnet, mekanik

**Version: Jobnet v4 · 26-11-2026.**

Versionen skrives i versionsfanen i regnearket, ikke som første linje i en resultatfil.
Uden den kan ingen se, hvilke regler et resultat er lavet efter. Den 26-11-2026 kørte to
sessioner side om side, hvor den ene brugte forrige version, og det blev først opdaget,
da de to ark viste forskellige job. Fejlen er usynlig, fordi resultatet ser rigtigt ud.


Jobnets fritekstfelt tager kun ét udtryk ad gangen, så det er flere separate
søgninger i stedet for én lang liste sider.

Kun søgedelen her er portalspecifik. Vurderingen står i `vurdering.md` og i profilen.
Søgeordene står i profilen, ikke her.

---

## SØGEDELEN

### Ingen tal i denne prompt er et facit

Antallet af stillinger per søgeord ændrer sig fra uge til uge, og det vokser
hurtigt. **Alle tal i dette dokument er daterede observationer, ikke instruktioner.**
Brug altid det tal, Jobnet selv viser på siden, og klik altid indtil knappen er væk —
uanset hvad der står her.

### Det vigtigste: du skal klikke "Indlæs flere job"

Jobnet viser kun **10 job ad gangen**. Resten ligger bag en knap nederst på siden.
En søgning med 148 træf viser altså 10 — du mangler 138, hvis du ikke klikker.

**Sådan gør du for hver søgning:**

1. Åbn URL'en.
2. Læs tallet øverst på siden: *"N stillinger"*. **Skriv det ned.** Det er dit facit
   for denne søgning.
3. Rul til bunden og klik **"Indlæs flere job"**.
4. **Bliv ved med at klikke, indtil knappen forsvinder.** Tæl ikke klik, og regn
   ikke på, hvor mange der skal til.
5. **Knappen kan forsvinde midlertidigt.** Er knappen væk, men antallet af kort
   under Jobnets eget tal, så vent og prøv igen, op til tre gange. Først når
   knappen er væk **og** antallet matcher, er søgningen færdig.

   Målt 26-11-2026 på søgeordet `logistik`: knappen forsvandt ved 30 af 121 kort,
   mens Jobnet stadig hentede flere, og den kom tilbage efter få sekunder. Uden
   denne kontrol ville 91 job være gået tabt, og listen ville have set komplet ud.

   Det var sammenligningen med Jobnets eget tal, der fangede det. Reglen om knappen
   var forkert, og tjekket reddede den. Derfor skal tjekket blive stående, også når
   det virker som dobbeltarbejde.
6. **Tæl jobkortene, ikke linkene.** Se nedenfor — det er en fælde.
7. Matcher antallet tallet fra trin 2?
   - Ja → gå videre til vurderingen.
   - Nej → knappen er sandsynligvis der endnu. Rul ned igen og klik videre.
8. Skriv i dit svar: *"søgte på X, Jobnet sagde N stillinger, jeg læste M"*.
   Er M mindre end N, så sig det tydeligt — så ved jeg, at der mangler noget.

### Fælden: jobkort er ikke det samme som jobnet-links

Cirka en tredjedel af opslagene linker direkte til virksomhedens eget
rekrutteringssystem — LinkedIn, Workday, HR-Manager, Workable — og ikke til
`jobnet.dk/find-job/<id>`.

Målt 25-11-2026 på `indkøb`: 62 jobkort, men kun 43 jobnet-links. Tæller du links,
mister du 19 job.

**Tæl altid jobkortene.** Begge slags links er fine at tage med i resultatet.

### Derefter

Vurdér hvert jobkort efter analysedelen nedenfor. Jobkortene viser titel, firma,
postnummer, ansøgningsfrist, publiceringsdato og et tekstuddrag.

For de job du vurderer som SØG eller MÅSKE: tag linket fra jobkortet.

**Åbn ikke de enkelte annoncer.** Tekstuddraget er nok til en screening.

### Søgningerne

**Søgeordene står i SKILL.md, ikke her.** Denne fil ejer kun mekanikken. Kør alle ord fra
spor A og spor B, ét ad gangen.

URL-skabelon, sæt søgeordet ind og URL-indkod det:

```
https://jobnet.dk/find-job?searchString=<ord>&regions=HovedstadenOgBornholm
```

Flerordsfraser sættes i anførselstegn og indkodes: `%22Supply+Chain%22`.
`s&op` skal sættes i anførselstegn: `searchString="s&op"`. Procentindkodning virker ikke
længere. Målt 30-11-2026 gav `searchString=s%26op` 2.600 stillinger, altså hele regionen,
mens `"s&op"` gav 1 hit.

Søgningerne overlapper kraftigt. Samme job dukker typisk op under to til fem ord. Noter hvilke
ord der fandt hvad, så målingen i SKILL.md kan opdateres.

### Dubletter mellem søgningerne

Søgningerne overlapper kraftigt. Samme job dukker typisk op under to til fem
søgeord. Fjern dubletter, og skriv alle de søgeord, der fandt jobbet, i
"Fundet af" — det er sådan jeg måler, hvilke søgninger der reelt bidrager.

---

## Dette er målt på Jobnet 25-11-2026

### Søgeord beskæres ikke

Denne fil indeholdt tidligere en begrundelse for, hvorfor der kun var otte søgeord. Den
begrundelse hvilede på præcision: ord, der gav meget støj eller få hits, blev fjernet.

**Den politik er omgjort.** brugeren har rigelig kapacitet til at læse støj, og et job, han aldrig
ser, kan han aldrig søge. Et søgeord fjernes derfor aldrig. Det måles, og målingen skrives ned.
Se SKILL.md, trin 1.

### Andet værd at vide

- **Jobnet overlapper næsten ikke med Jobindex.** 695 af 776 job i det samlede
  regneark blev kun fundet på én portal. Derfor skal begge køres.
- **Jobnet er den eneste portal, hvor det offentlige for alvor er med** — Forsvaret,
  regioner, kommuner og styrelser. Det er samtidig den største støjkilde.
- **Antallene vokser hurtigt.** Fra september til november gik `sourcing` fra 5 til
  41 stillinger, `supplier` fra 65 til 148 og `logistik` fra 91 til 120. Et tal i
  denne prompt er forældet inden for få uger.

---

## Hvis noget driller

**Listen stopper ved 20 job.** Du har ikke klikket "Indlæs flere job". Se ovenfor.

**Søgningen giver et absurd højt tal.** Et `&` midt i et søgeord afkorter `searchString`,
så søgningen bliver til noget andet. Sæt ordet i anførselstegn: `"s&op"`. Procentindkodning
(`%26`) løste det indtil 26-11-2026, men ikke længere: den 30-11-2026 gav `s%26op` 2.600
stillinger. Den gamle måling af samme fejl: `s&op` målte 3.175 hits af netop
den grund.

**Gem et mellemresultat.** Efter alle søgninger på én portal: skriv SØG og MÅSKE ind i
regnearket med det samme, med dubletter fjernet på tværs af søgeordene, før du går videre til
næste portal. En kørsel, der falder, skal ikke starte forfra.

**Claude mister overblikket i de store søgninger.** Del `logistik` og `supplier` op i flere
batches. De gav 91 og 65 hits i september.

**Knappen "Indlæs flere job" forsvinder ikke.** Så er der flere job, end du tror. Bliv ved.

**Knappen holder op med at virke midt i en søgning.** Set en gang: 50 af 66 job var hentet, og
så skete der ikke mere. Genindlæs siden og tag resten.

**Vurderingerne bliver slappe hen mod slutningen.** Start en frisk samtale per gruppe af
søgeord.

**Tælleren hænger på et søgeord uden resultater.** Jobnet skriver "Ingen stillinger", ikke
"0 stillinger", og viser et kort uden job. En tæller, der leder efter mønstret
"N stillinger", finder aldrig noget. Mål teksten "Ingen stillinger" som nul. Målt 30-11-2026.

**Og den skriver "1 stilling" i ental.** Et søgeord med ét hit matcher derfor ikke et regex på
"stillinger". Brug `([\d.]+)\s*stilling(er)?\b`. Målt 01-12-2026: syv ord blev afvist af en
kontrol på det grundlag.

### Vent, til tallet står på siden

**Ændret 02-12-2026.** Jobnet er en SPA, så `iframe.onload` fyrer, længe før resultaterne er
tegnet. En fast pause på tre sekunder er ikke nok, og konsekvensen er, at forrige søgeords
resultater bliver tilskrevet det næste.

**Poll, indtil teksten indeholder enten `stilling`, `stillinger` eller `Ingen stillinger`**, med
mindst 15 sekunders tålmodighed.

**Løber ventetiden ud, så skriv TIMEOUT i målingen, aldrig nul.** Et nul og et ulæst tal er to
forskellige ting. En matrix, der blander dem, får et ord fjernet på et forkert grundlag. Målt
01-12-2026: `procesforbedring` gav "1 stilling", men tælleren nåede timeout, og jeg
konkluderede, at fejlen var regex alene. Den var begge dele.

**Jobkort er ikke unikke job.** Målt 30-11-2026 gav `logistik` 111 kort, men 105 unikke
kort-id'er. Samme job ligger under flere id'er: Genmab Senior Manager stod to gange, GN
både under GN Group og ReSound. Tæl kort, når du kontrollerer mod Jobnets eget tal. Tæl
unikke job, når du opgør nye fund.

**Jobnet sætter selv `kmRadius=50`** i sine kald, selv om URL'en kun har
`regions=HovedstadenOgBornholm`. Godt at vide, når afstandsreglen skal bruges: Bornholm er
med i regionen, men ikke inden for 50 km.

**Backend-API'et kan ikke bruges.** `/bff/FindJob/Search` har den fulde annoncetekst, men
et direkte kald giver HTTP 401 uden en CSRF-header. Det må ikke omgås. Kun knappen virker.

## Målt 05-12-2026

**Jobnets DOM er skiftet fra `article` til `li`.** Kortene var `article`-elementer den 2.
december og er `li`-elementer den 5. december. En tæller, der kun kigger efter `article`,
fik M=0 på alle otte søgeord og så ud som om Jobnet var tomt. Brug et selektor-fallback:
`article` med "Frist:" først, ellers `li` med både "Frist:" og "Kopiér annonce-ID". Det var
sammenligningen med Jobnets eget tal, der fangede det, præcis som ved knap-fejlen.

**`sessionStorage` overlever navigation på jobnet.dk.** Det gør to ting mulige. Du kan lægge
rækkerne fra hvert søgeord i `sessionStorage` og først dumpe dem til sidst, og du kan lægge
selve høsterens kildekode der og `eval()`'e den efter hver navigation i stedet for at sende
den med hvert kald. Målt over otte navigationer i træk uden tab.

**Men en fane, der lukkes, tager `sessionStorage` med sig.** Skriv til disk undervejs, ikke
kun til sidst. Målt 05-12-2026: 233 rækker lå kun i samtalen, samtalen blev komprimeret, og
det, der blev skrevet ned bagefter, havde forkortede titler. Firmaer og frister var rigtige,
titlerne var glattet ud, og en glattet titel bryder sporet tilbage til annoncen. Høstet forfra.

**`ms` under cirka 100 på en nyindlæst side betyder, at tallet ikke er læst fra den nye side.**
Målt på `fullstack`: tælleren svarede efter 14 ms. Tallet viste sig at være rigtigt, men det
kunne lige så godt have været forrige søgeords. Verificér med en tvungen pause, før du går videre.

**Annonce-ID skal hentes under høsten, ikke bagefter.** Uden ID kan listen kun få et søgelink,
og et søgelink rammer ikke altid annoncen. Tag ID'et med, mens kortet er på skærmen.
