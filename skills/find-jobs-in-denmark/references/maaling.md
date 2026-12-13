# Målingen, der beskærer ordlisten

Læses i trin 1. Uden den vokser ordlisten, og hver kørsel bliver langsommere uden at finde
mere.

Et CV giver gerne 40 mulige søgeord. De fleste af dem henter de samme job. Målingen afgør
hvilke, og den afgør det på tal fra brugerens egen portal, ikke på en antagelse.

## Tre tal pr. ord pr. portal

| Tal | Hvad det er | Hvor det kommer fra |
|---|---|---|
| `hits` | Hvor mange opslag ordet gav | Portalens eget tal, ikke antal rækker du fik |
| `nye` | Hvor mange job **kun dette ord** fandt | Flettet mod de øvrige ords fund i samme kørsel |
| `porten` | Hvor stor en andel af `hits` titelporten smed væk | Trin 2 |

`hits` alene siger intet. Et ord med 119 hits, der alle også findes af et andet ord, er
værdiløst. Det er `nye`, der afgør, om ordet betaler sig.

## Reglerne

**Nul `nye` to kørsler i træk, så ud.** Ikke efter én. En kørsel er et øjebliksbillede af
arbejdsmarkedet, og et ord kan give nul nye i en uge og tre i den næste. To på stribe er et
mønster.

**Over halvdelen smidt væk af porten, så markeret som støjende.** Ordet bliver ikke fjernet,
men det skrives i versionsfanen med sine tal, så brugeren selv kan vælge. Målt 05-12-2026:
`agent` gav 76 hits, hvoraf 44 var Sales Agent og Ramp Agent. Det er 58 procent, og ordet var
ikke værd at beholde.

**Et fjernet ord bliver skrevet ned, ikke slettet.** `maaling.json` holder det med
`status: "ude"` og tallene, der fjernede det. Ellers kan en senere kørsel ikke se, at ordet er
prøvet, og listen begynder at svinge.

**Et nyt ord får to kørsler.** Tilføjer brugeren et ord, eller udleder trin 0 et nyt fra et
opdateret CV, så måles det to gange, før reglen om nul `nye` gælder.

## maaling.json

```json
{
  "version": 1,
  "koersler": [
    { "dato": "2026-12-13", "plugin": "0.1.0", "portaler": ["jobnet", "jobindex", "linkedin"] }
  ],
  "ord": {
    "jobnet": {
      "udvikler":        { "status": "inde", "hits": [131], "nye": [84], "porten": [0.21] },
      "software engineer": { "status": "inde", "hits": [22], "nye": [9], "porten": [0.09] },
      "angular":         { "status": "ude",  "hits": [8, 6], "nye": [0, 0], "porten": [0.0, 0.0],
                           "ud_fordi": "nul nye i to kørsler, 05-12 og 11-12" }
    }
  }
}
```

Listerne er i kørselsrækkefølge, nyeste sidst. Tre kørsler giver tre tal. Det er med vilje:
en tendens er mere værd end et enkelt tal, og en tendens kan ikke ses i et felt, der
overskrives.

## Hvordan `nye` regnes ud

Søg ord for ord og gem hvert ords fund for sig. Flet derefter, og for hvert ord tæl de job,
der **kun** optræder under det ord. Det er `nye`.

Gør du det omvendt, altså fletter først og regner bagefter, kan du ikke længere se hvilket ord
der bragte hvad, og målingen er tabt. Det er den eneste grund til, at råfundene gemmes portal
for portal og ord for ord i trin 1.

## Hvad målingen ikke kan

**Den kan ikke se et job, ingen af ordene fandt.** Et ord med nul nye er nul nye *blandt de
ord, der blev prøvet*. Mangler hele faget et ord, ses det ikke i tallene.

Derfor skal trin 0 læse CVet igen, hver gang brugeren lægger et nyt CV ind, og derfor står der
i `cv-til-profil.md`, at ordlisten vises i svaret, før der søges. Det er brugeren, der kan se,
at der mangler et ord. Tallene kan ikke.

**Den måler ikke kvalitet, kun nyhed.** Et ord kan give 20 nye job, som alle er forkerte. Det
fanger titelporten og trin 4, ikke målingen. `porten`-tallet er det tætteste du kommer på et
kvalitetsmål i trin 1.
