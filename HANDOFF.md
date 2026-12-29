# Handoff: Skjer i Ålesund

Kort oversikt. All detaljert historikk (beslutninger, forslag som ikke ble valgt, testnotater per dato) ligger i `docs/HANDOFF-arkiv.md`: søk der (`grep`) ved behov, ikke les hele filen.

## State as of 29 Dec 2026
- Live på https://kaskjerda.no/ (repo: Pedersen2k/skjer-i-alesund). Ca. 150 kommende arrangementer.
- Sync hver andre time 06–22 (`oppdater.yml`, også på push til main). Varsler kommer som GitHub-issues til eieren.
- 24 Nov: GitHubs cron leverte bare ca. 2 av 18 kjøringer om dagen (ofte timer for sent). Nå starter `klokke.yml` oppdateringen hver andre time (06:17–22:17 norsk tid): den sover til neste tidspunkt og starter seg selv på nytt med `workflow_dispatch` (offentlig repo, gratis minutter); cron hver 3. time starter klokka igjen hvis kjeden ryker. Publiseringen (`deploy-pages`) prøver nå tre ganger med ventetid, fordi GitHub to ganger på rad ikke fant opplastingen («No artifacts named github-pages»). Vakt-oppgaven (`trig_01LynTH5ThdCUziUnoPQrC4j`) er slått av av serveren (krevde brukskreditt) og ser bare etter `schedule`-kjøringer: må skrives om før den slås på igjen.
- Instagram-poster som lages automatisk som issues: Helgepost (tors), «Helga i ett sveip» (`panorama.yml`, tors kveld), «Under hundrelappen» (søn) og «Uka i Ålesund» (man) via `ukepost.yml`. Ukepost-workflowen er bare prøvd for hånd; første planlagte kjøringer er 22.–23. nov.
- 17 Nov: «I kveld»-historie hver morgen (`ikveld.yml`, `scripts/ikveld.py`, variant G «Hemmelig liste» med farge etter ukedag; forslag i `docs/ikveld-historie/`). Erstatter dagsbildene i «Uka i Ålesund». Lenke `kaskjerda.no/i-dag/?ref=ig-story`: sjekk «ig-story» i GoatCounter om 2–3 uker (30 dager før start: ig ~15, Facebook ~6, Google ~500 besøk).
- 24 Nov: `get()` i `sync.py` prøver én gang til (5 s) ved tidsavbrudd/brudd/5xx før varsel. `oppdater.yml` kjører ikke på push som bare endrer `docs/` eller `.md`, og planlagte kjøringer hopper over når en oppdatering startet den siste timen (jobben `sjekk`). Engangsrettelsen (`addedat.json`) er fjernet.
- Alle forsøk fra 1. nov (I kveld-linja, stjerne S4, overgang O3, tom liste T7) er permanente.
- 30 Nov: Bypatrioten nevnes ikke lenger i notater (eierens ønske); alle «Kilde: Bypatrioten» er fjernet fra manual.json, julebord.json og overrides.json (se CLAUDE.md).
- 2 Dec: Tikkio-listen inneholder også Langevåg/Eidsnes-arrangementer, men `sync.py` tar dem ikke med selv («0 nye»): de må legges i `manual.json` med Tikkio-lenke (pris og klokkeslett står på Tikkio-siden). En agent meldte 7 arrangementer som lagt inn uten at de var pushet; de ble lagt inn og publisert av Claude via PR #341: Langåpent i Apotekergata (3. des), Taretausenes julekonsert, Hver gang vi møtes, Musikk under julestjernen, Juletapas på Rorbua, Heim til jul, Romjulsballuba. Sjekk alltid at `manual.json` på `main` faktisk har det en agent sier. Kirkekalenderen (`kyrkja.alesund.no`) og arrangørsider laster innhold med JavaScript, og Facebook blokkerer roboter: be eieren lime inn tekst eller bruk Bypatrioten som idekilde med arrangørens egen lenke. En full `sync.py` lokalt tok ca. 10 min.
- 2 Dec (daglig julesjekk + julebord): la inn Håp i ei gryte (3. des), Moljegapet blandakor (3. des) og Mens vi venter (Forum, 4. des), samt julebord på MS Bruvik 12. des (pris står ikke på siden; kilde `cruise-service.no/en/event`, sjekk den for nye datoer) og Beatles-kvelden på Scandic Parken markert fullt. Tikkio-listen (174) er gjennomgått: alt i Ålesund-området er med, resten ligger i Molde/Volda/Ørsta/Ulsteinvik/Stranda/Vestnes/Tresfjord og tas ikke med. Bypatrioten-kalenderen (4 sider) sammenlignes mest effektivt med `events.json` per dato og tittel; fast tilbud (bibliotek, strikkekafé, Tedans på Brosundet, Hjørundfjordtur) legges ikke inn. Strawberry (Quality-hotellene) blokkerer roboter og ble ikke sjekket: be eieren lime inn teksten. Julegrantenning var 29. nov (over).
- 29 Dec (2027-dekning): Tikkio-arrangementer i nabostedene (Sula, Giske, Skodje, Tennfjord, Vatne, Ørskog m.fl., `NEAR_TOWNS` i `sync.py`) tas nå med automatisk. Står samme Tikkio-lenke og dato i `manual.json` eller hos Devoldfabrikken, vinner den håndskrevne, men får manglende pris og status fra Tikkio (`merge_tikkio()`). Parken selger også billetter til konserter i kirker, Sobra, Forum og Gomerhuset: `parken_place()` leser «Hvor:» og viser riktig sted. Parkens sjangre dans/teater/foredrag blir `show`. Lagt inn for hånd: litteraturfestivalen 28.–30. jan (det som ikke er i Parken), Jugend, SpireFest, Sjømatfestivalen, Barnas Dager, Maraton, Matfestivalen, Spjelkavik Cup, Brosundet i januar. Tikkios Ålesund-liste mangler av og til store festivaler (Jugend, SpireFest): søk etter dem.
- Følges opp 2027: Dvořák-konserten (Parken 18. april, aaso.no 18. mars), Historiske dager (dato ikke bekreftet av Sentrumsforeningen), AaFK-terminlister (kvinner hentes igjen fra 1. feb; seriestart hjemme 3. april), nye Brosundet-datoer etter 27. jan, program for festivalene. Nettsteder leses med web-fetch når miljøet sperrer dem for curl.

## Filer
| Fil | Hva |
|---|---|
| `index.html` | Hele forsiden (HTML/CSS/JS), leser `data/events.json` |
| `scripts/sync.py` | Henter Tikkio, Parken, AaFK, Dampsentralen, O'Connor's, Viti, Fabrikken, Liv & Røre, Forum, Vino Bar, Sobra, Devoldfabrikken; slår sammen, bruker overrides, skriver `events.json`, `past.json`, `renamed.json` |
| `scripts/pages.py` | Bygger `_site/`: undersider, sitemap, 404, delingsbilder, ukepost-/panoramabilder |
| `scripts/helgepost.py`, `ukepost.py`, `ikveld.py`, `panorama.py`, `delingsbilde.py`, `kino.py`, `nytt_i_dag.py`, `indexnow.py` | Hjelpeskript |
| `data/manual.json`, `overrides.json`, `julebord.json`, `jul.json` | Håndredigerte data (events.json er generert, aldri rediger) |
| `data/status.json`, `status.html` | Skjult dashboard `status/` |
| `docs/` | Mockuper og forslag (ikke publisert); `docs/HANDOFF-arkiv.md` er full historikk |

- 9 Dec: Google-synligheten falt ca. 97 % over natta 17.–18. nov. (Search Console: sidene er fortsatt indeksert, 293, men «Oppdaget – ikke indeksert» steg til 78; ingen manuelle tiltak; passer med kjernenyheten 10.–24. nov. og mange maldrevne sider). Tiltak 1: «er over»-sidene (165) har `noindex,follow` (`past_event_page()`, `robots=` i `_page()`). Planlagt, ikke gjort: noindex på arrangementssider uten notat og pris, høyere terskel for scene-/månedssider, noindex på `i-morgen/`, `i-kveld/`, `denne-uka/`. Sjekk Search Console igjen etter Googles desember-oppdatering.

## Faste rutiner
- **Daglig julesjekk** (Claude-oppgave `trig_011NAMxmv4Q1oyjsyo9JttDG`, hver dag kl. 07:41 til 27. des; eieren krever at dette gjøres HVER dag): ny økt sjekker Bypatrioten, Tikkio (inkl. Langevåg/Skodje/Tennfjord, som eieren vil ha med), Parken, kirker, julebord-steder og julegrantenning, legger det som mangler i `manual.json`/`julebord.json`, merger og publiserer. Skru av etter jul.
- **Ukentlig julesjekk** (Claude-oppgave, mandager 10:23 til 21. des): Bypatrioten, Fjord Norway, Atlanterhavsparken, julegrantenning, kyrkja.alesund.no. Nye desemberkonserter hos Parken er ofte julekonserter uten «jul» i tittelen: legg dem i `data/jul.json` `include`.
- **Vakt** (`trig_01LynTH5ThdCUziUnoPQrC4j`): sjekker at planlagte kjøringer går. Skru av etter jul. Hvis planlagte kjøringer stopper: slå workflowene av og på i Actions, eller merge en liten endring i workflow-filene.
- **Julebord**: sjekk Scandic Parken, MS Bruvik, Hotel 1904 og Quality-hotellene hver uke i november. Neste høst: tøm `julebord.json` og julebord i `manual.json`.
- Etter at kategori eller tittel er feil på nye arrangementer: rett i `overrides.json` (nøkkel = tittel-slug, eller `parken-<nr>`). Dans/ballett/film/foredrag blir ofte gjettet som `konsert`; eieren vil ha `show`.

## Åpne beslutninger og neste steg
1. **Search Console-gjennomgang nr. 3 (1. des.)**: gjort 17. nov (516 klikk, 18 320 visninger, CTR 2,82 %, posisjon ~6; brede søk som «hva skjer i ålesund i dag» er kommet opp av seg selv, avsluttede arrangementssider gir lite, tittel med pris (#155) ikke bevist, titler uendret). Påminnelse 1. des. kl. 09:30 (`send_later`, `trig_0151exxYTsWUhEBRbfprSA2g`; kommer kanskje ikke til en ny økt, så sjekk datoen selv): be om ny zip-eksport og sammenlign med 17. nov, se på julesidene, `julemarked-i-alesund/` (610 visninger, 1,8 % CTR) og scenesidene; ett tiltak om gangen. Detaljer i `docs/HANDOFF-arkiv.md` ("17 Nov 2026: Search Console review no. 2").
2. **Lenker og omtale** (viktigst for trafikk): e-poster til Visit Ålesund, Parken, Løvenvold, Terminalen, Fabrikken; pressetips (julebord-oversikten); eventuell e-post til Bypatrioten om lenkebytte. Claude har tilbudt utkast, ikke skrevet.
3. **Tillatelse**: spør Tikkio før siden promoteres bredt eller `arrangor/` merges/promoteres (vilkårene krever tillatelse for automatisk innhenting og republisering).
4. **Festivalsider 2027** (eierens prioritet 1): tre runder forslag i `docs/festival-forslag*.html`, ingenting valgt. Ålesund Live, WENIFF 4. mars, Warriors of Steel 28. mai, Spirefest 10.–11. sept.
5. **Brosundet ETTER SEKS**: legg inn 2027-datoer når Brosundet publiserer dem.
6. **Musikkquiz på Liv & Røre** er `uncertain` (kl. 18/19): spør Liv & Røre, så kommer quizene med i «Under hundrelappen».
7. «Rigget for fremtiden» (Dampsentralen 17. nov.) står som `konsert`, er trolig fagseminar med rart klokkeslett.
8. Rydding i `docs/` (9,6 MB, ca. 70 forslag, mange avgjort): gå gjennom med eieren etter jul. Ikke del opp `sync.py`/`pages.py` før etter jul.
9. Bing Webmaster Tools (import fra Search Console), «Gratis og billig»-side, kino-gjennomgang på mobil, AaFK-priser (TicketCo), Aalesunds Museum (Elfsight-widget), iPhone-delingskompass (parkert til nyttår), store mobildesign (parkert til etter jul).
10. Sjekk GoatCounter om noen uker: `nytt/fane`, `lagre/*`, `delt/*`, `sok/*`, `side/*`.
11. **Flimmer** (stearinlys-maskot, eierens beslutning 27. nov.): en ny reel hver adventssøndag (6., 13., 20. des.), laget med `docs/advent-forslag/reel.py` (+ `lag.py` for karusell). 29. nov. = første lys; 6. des. tenner Flimmer lys nummer to osv. Første sett (karusell, reel, historie) ligger i `docs/advent-forslag/`. Bildene postes manuelt av eieren.

## Gotchas
- Miljøet blokkerer trolig den live siden; test lokalt: `python3 scripts/sync.py`, `python3 scripts/pages.py`, `python3 -m http.server -d _site`. En full `sync.py` kan henge i 10+ minutter: for å teste manuelle arrangementer, legg dem i en midlertidig `events.json`, bygg med `pages.py`, og `git checkout data/events.json` (aldri commit den).
- Boten committer ofte: `git pull` før `git push`. Etter squash-merge: merge `origin/main` inn i branchen (force-push nektes). HANDOFF-endringer når `main` bare via PR.
- `www.`-domener må tillates separat i miljøets nettverksinnstillinger. Sider som blokkerer roboter (Billetto, strawberry.no): ikke omgå, be eieren lime inn teksten.
- Ikke `pkill -f` med mønster som matcher egen shell. Playwright: `npm i playwright-core` og `executablePath: '/opt/pw-browsers/chromium'`.
- Parken kan svare 429: `sync.py` har ventetid og beholder forrige data for feilede sider.
- Tikkios oversikt sier alltid «på lager»; utsolgt-status leses fra hver arrangementsside.
- Samme sted kan komme med ulik skrivemåte fra ulike kilder (Tikkio «Spjelkavik Kyrkje», manual.json «Spjelkavik kirke»). Eieren vil at de ALLTID slås sammen: legg skrivemåten i `SAME_VENUE` øverst i `sync.py` (små bokstaver → navnet som vises). Sammenslåingen skjer etter at id-ene er laget, så adressene til arrangementssidene endres ikke.
- Parken merker nesten alt «få billetter igjen» (også konserter et halvt år fram). Stol bare på det de siste 14 dagene (som `fewOk` i `index.html`), også i Instagram-poster.
- Instagram-poster: stor tekst (titler ≥ 50 px, mange bilder med få rader). Verifiserte kontoer for tagging: @terminalen_byscene, @lovenvoldtheater, @dampsentralen, @livogrore_moa, @oconnors_alesund, @bryt_tapas, @aalesundsfk, @parken_kulturhus, @sobrascene, @aalesundsfk_kvinner.
