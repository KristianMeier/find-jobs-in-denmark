# Fristen er et signal, ikke en dato

Læses i trin 4, sammen med `vurdering.md`.

Et datofelt i en annonce er ikke et bevis på, at annoncen stadig tager imod. Målt på rigtige
kørsler:

| Portal | Feltet | Hvad der var galt |
|---|---|---|
| it-jobbank | `validThrough` i annoncens JSON-LD | **Forkert i 12 af 18 målte annoncer.** Feltet er, hvornår opslaget udløber hos portalen, ikke hvornår arbejdsgiveren lukker |
| The Hub | `expirationDate` | Samme problem: portalens udløb, ikke arbejdsgiverens frist |
| LinkedIn | fritekst i annoncen | To annoncer havde en frist, der var overskredet, mens opslaget stadig var åbent |
| Jobindex | ingen frist på teaseren | Fristen står i arbejdsgiverens egen annonce, ikke på Jobindex' side |

To fejl kostede konkret: en annonce var skrevet til 2027-01-01, og en anden til "2. mar.", mens
annonceteksten begge steder sagde **"løbende"**. Havde listen troet på datoen, var de to job
havnet nederst i stedet for øverst.

## Det, du skriver i stedet

Et felt med tre mulige værdier, og ingen gætterier.

| Værdi | Hvornår |
|---|---|
| `åben` | Annoncen har en synlig ansøg-knap eller et ansøgningslink |
| `lukket` | Annoncen siger udtrykkeligt, at den ikke længere tager imod |
| `ukendt` | Du kan ikke se nogen af delene |

**`ukendt` bliver aldrig `lukket`.** Et job, der måske er åbent, skal med på listen. Omvendt
siger `åben` kun, at der var en knap, da du så på den, ikke at arbejdsgiveren læser med.

Skriv datoen ved siden af, med kilden: `frist: snarest (annonceteksten)`,
`frist: 2026-12-20 (arbejdsgiverens side)`, `frist: ukendt (it-jobbanks validThrough afvist)`.
Så kan en læser se, hvor tallet kommer fra, og hvorfor det ene blev kasseret.

## Sådan ser du det pr. portal

**Arbejdsgiverens egen side**, hvor `download_jobs.py` som regel ender: en knap eller et link
med `Ansøg`, `Søg stillingen`, `Apply`, `Apply now`, `Send ansøgning`. Ingen knap plus en
sætning om, at stillingen er besat, er `lukket`.

**LinkedIn**: et jobkort uden ansøg-knap er `ukendt`, ikke `lukket`. LinkedIn holdt op med at
vise lukkebanneret til gæster, så en manglende knap er det eneste, der er tilbage, og det kan
også skyldes, at siden ikke blev indlæst færdig.

**it-jobbank og Jobindex**: ingen af dem viser fristen pålideligt på listesiden. Fristen står i
arbejdsgiverens annonce, som er den, der er hentet ned. Læs den der.

**The Hub**: annoncen siger som regel ikke noget om frist. Så er svaret `ukendt`, og det er et
ærligt svar.

## Hvad der ikke tæller

**En tom jobliste hos arbejdsgiveren er ikke et bevis.** Mange karrieresider indlæser listen
med JavaScript. Ser du nul stillinger, kan det lige så godt være, at siden ikke blev færdig.

**Et gammelt opslagsdato er ikke en lukning.** Målt: en annonce fra "4 weeks ago" var stadig
åben. Alder og lukning er to forskellige ting, og kun den ene kan ses.

**En sætning om, at stillingen besættes løbende, er ikke en frist.** Den betyder det modsatte:
der er ingen frist, så jobbet skal øverst, ikke nederst.
