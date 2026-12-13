# Vurderingen

Læses i trin 4 i SKILL.md, efter at annoncerne er hentet ned i trin 3.

**Vurdér på annonceteksten fra disken, aldrig på titlen.** Målt 25-11-2026 på en rigtig
kørsel: af 37 job, hvor annoncen bagefter blev læst, skiftede 17 vurdering. Titelporten i
trin 2 er ikke en vurdering, og et job, der kun er vurderet på titlen, er ikke vurderet.
Står jobbet i `_ikke-hentet.md`, så markér `Tekst læst? nej` i stedet for at gætte.

Denne fil ejer **metoden**: skalaen SØG, MÅSKE, HENVENDELSE, NEJ, reglerne for krav om år,
gruppering efter firma og hvordan et `Hvorfor` skrives. Intet herfra er personafhængigt.

**Fakta om personen står i `profil.md`,** som trin 0 skriver ud fra CVet. Aldrig her. Står et
tal to steder, bliver det ene forkert først.

| Hvad du slår op i `profil.md` | Bruges til |
|---|---|
| Titler, arbejdsgivere, perioder, hvad personen leverede | **Her slås annoncens krav op** |
| `aar_erfaring`, kaldet *N* herunder | Reglen for krav om antal år |
| By, pendlerafstand, sprog | Afvisning på afstand eller sprog |
| `fravalg`, hvis brugeren har skrevet nogen | De hårde NEJ |

**Uden CVet kan en vurdering kun afvise, ikke argumentere.** Så bliver hvert `Hvorfor` et gæt,
og et gæt kan ikke efterprøves.

Pluginnet opfinder ikke hårde fravalg. Har brugeren ikke sagt, at en branche eller en
arbejdsgiver er udelukket, findes der ingen. Det er bedre at vise et job, brugeren selv
afviser på et sekund, end at skjule et, han ville have søgt.

---

### Krav om antal års erfaring

Uden en fast regel afhænger udfaldet af, hvilken model der kørte, og hvor langt inde i
samtalen den var. Målt den 26-11-2026: to kørsler var uenige om 12 af 25 fælles job, og
elleve af de tolv gik samme vej, hvor den ene kørsel var den optimistiske. Ambu Global
Business Owner var SØG i den ene og MÅSKE i den anden.

**Tallet for personens samlede erfaring hentes fra `profil.md`.** Skriv det ikke
ind her. Kald det herunder *N år*.

| Kravet | Vurdering |
|---|---|
| **Ledelseserfaring**, han ikke har (fx "10+ years of leadership", "5 års personaleledelse") | **MÅSKE**, og skriv kravet i forbeholdet |
| **Samlet erfaring** op til 2 år over *N* | Må gerne være **SØG**, men nævn det i forbeholdet |
| **Samlet erfaring** mere end 2 år over *N* | **MÅSKE** |
| **Erfaring fra en bestemt type virksomhed** (fx "4+ år fra managementkonsulenthus", "fashion essential") | **MÅSKE**, og skriv kravet ordret i forbeholdet |

### Et krav i annoncen giver aldrig NEJ

**Ændret 02-12-2026.** Linjen ovenfor sagde indtil i dag "MÅSKE eller NEJ, efter hvor centralt
det er i opslaget". Det var i modstrid med `sammenflet.md` trin 3b, som er den gældende regel
fra 30-11-2026.

**Skelnen er denne, og den blev blandet sammen:**

| | Eksempel | Udfald |
|---|---|---|
| **Rollen er forkert** | Et hårdt fravalg i profilen | **NEJ.** Jobbet kommer ikke i arket |
| **Rollen er rigtig, men annoncen kræver noget, personen mangler** | GxP, told, 10 års erfaring, "4+ år fra konsulenthus" | **MÅSKE**, med kravet skrevet ordret |

**Hvorfor:** et NEJ kommer ikke i arket, så det, der sættes til NEJ, ser personen aldrig. Et
krav er derfor en beslutning truffet på personens vegne om noget, personen selv er bedst til at
afgøre. Kørslen 01-12-2026 fjernede 29 af 97 job efter læsning, og de 29 blev aldrig vist.

**Og det kan ikke måles konsistent.** Målt 26-11-2026: to kørsler var uenige om 12 af 25 fælles
job, og forskellen var alene, hvor optimistisk modellen var omkring krav. Elleve af de tolv gik
samme vej. En fast regel fjerner den varians.

**NEJ findes stadig, på fire grundlag:** et hårdt fravalg i profilen, en udelukket arbejdsgiver,
en lukket annonce, og et faktum i profilen (ingen sikkerhedsgodkendelse, afstand over radiussen).
De to sidste er ikke krav, de er fakta.

### Tre forbehold, der opstod under kørslen 26-11-2026

| Situation | Vurdering |
|---|---|
| **Krav om tidligere sikkerhedsgodkendelse** | **NEJ.** Står som faktum i `profil.md`. PA Consulting kræver det, og den ene kørsel fangede det, den anden ikke |
| **Freelance, vikariat, projektansættelse eller tidsbegrænset** | Højst **MÅSKE**, og skriv det i forbeholdet. Set hos Tessero (freelance), HelloFresh (barselsvikariat), Danish AM Hub (projektkonsulent) og LEO Pharma ("Temporary 18 mos"). En engelsk annonce skriver det tit kun i parentes i titlen |
| **Talentbank og åbne opfordringer** | "Vi søger ikke aktivt til denne rolle lige nu", "send os dit CV". Det er ikke en stilling, så det er hverken SØG eller MÅSKE. Er firmaet rigtigt efter kriteriet nedenfor, så sæt **HENVENDELSE**; ellers **NEJ**. Set hos Thursday Consulting 30-11-2026 |
| **Kun "Danmark" som sted** | Find den reelle arbejdsplads i annoncen. Kan den ikke findes: **MÅSKE** med forbeholdet "lokation uklar". Danfoss Global Inventory Manager stod som Danmark, men hovedsædet ligger i Nordborg, over 50 km væk. Ambu Category Manager viste sig at ligge i Xiamen |

### En tidligere afgjort lokation må ikke genbruges

**Tilføjet 02-12-2026.** Læs lokationen i dagens annonce. Samme stilling hos samme firma kan
være slået op på en ny adresse, og et firma har tit flere. Danfoss Global Inventory Manager blev
udeladt på Nordborg som lokation, men afgørelsen var fra en tidligere kørsel, ikke fra dagens
tekst.

**Et udelukket firma genbruges derimod altid.** Det er en beslutning om firmaet, ikke om
annoncen, og den ændrer sig kun, når personen siger det.

### Vurdering: SØG · MÅSKE · NEJ

**SØG** — jobbet rammer spor A eller B på det rigtige niveau, og jeg ville bruge en
aften på en ansøgning.

**MÅSKE** — reelt overlap, men et forbehold: niveauet, afstanden, en manglende
kernekompetence, eller at jobkortet er for tyndt til at afgøre det. **Vær large med
MÅSKE i spor B** — titlerne der er vagere, og jeg frasorterer hellere selv.

**NEJ** — ikke relevant. Tæl dem, skriv dem ikke ud. **Et NEJ kommer ikke i arket**, så det,
der sættes til NEJ, ser personen aldrig. Derfor er et NEJ en beslutning truffet på personens
vegne, og den må kun hvile på et hårdt fravalg, en udelukket arbejdsgiver, en lukket annonce
eller et faktum i profilen, aldrig på et krav i annoncen.

---

### Udelukkede arbejdsgivere

**Listen står i `profil.md`.** Sæt NEJ uden videre vurdering, og skriv
grunden fra listen. brugeren afviste fire stillinger på det grundlag i november, og prompten
kunne ikke se det, fordi den ikke havde begrebet.

### Gruppér efter firma, før du vurderer

**Grupperingen går også på tværs af loggen.** Står firmaets bedste opslag allerede i
ansøgningsloggen, så gælder den bedste stilling stadig som valgt, og de nye opslag hos samme
firma vurderes op mod den, ikke mod hinanden. Skriv i Note, hvilket opslag der allerede er
søgt. Set 30-11-2026 hos DSV, Agilent, LEO og Novonesis.

Har ét firma flere åbne stillinger, så vurder dem **sammen** og vælg den bedste. Ambu havde fire
opslag i november-listen, og der blev skrevet til de to, brugeren står svagest på. Læseren af den
ene sagde det selv: store ERP-programmer har altid flere roller end dem, de annoncerer, og det
er den egentlige information i annoncen.

### HENVENDELSE som udfald

**"Rigtigt firma" betyder tre ting**, og mindst to skal passe, ellers er det ikke en
HENVENDELSE, men et NEJ: firmaet har egen forsyningskæde eller sælger drift og proces som
ydelse · det ligger inden for radius · det har mere end én relevant funktion, så der er noget
at spørge efter. Et firma, hvor den eneste tænkelige rolle er den, der lige er fravalgt, er et
NEJ. Kriteriet blev tilføjet 30-11-2026, fordi ingen af de to testkørsler brugte HENVENDELSE
en eneste gang.

Er den bedste stilling hos et rigtigt firma et klart nej på niveau, så sæt **HENVENDELSE** i
stedet for en ansøgning, og skriv hvilken rolle der skal spørges efter. Fire HR-læsere tilbød
uopfordret at ringe om en anden stilling i samme hus. Se
`6-rapporter/hvor-laeserne-siger-du-skal-soege.md`.

### Sporet skal med i outputtet

Byggeren vælger brevets titellinje efter sporet. Står der "8 år i Supply Chain, end-to-end"
øverst i et brev til et spor B-job, læser modtageren det som en ansøgning til et andet fag. Tre
læsere nævnte netop den linje som en del af afslaget.

### Vurdering

**SØG** rammer spor A eller B på rette niveau, og det er værd at bruge en aften på en ansøgning.

**MÅSKE** har reelt overlap med ét forbehold: niveauet, afstanden, en manglende kernekompetence,
eller at jobkortet er for tyndt. Vær large med MÅSKE i spor B, titlerne er vagere dér.

**HENVENDELSE** er rigtigt firma, forkert stilling.

**NEJ** tælles, men skrives ikke ud. Undtagelsen er udelukkede arbejdsgivere, som skrives med
grund, så de kan genfindes.
