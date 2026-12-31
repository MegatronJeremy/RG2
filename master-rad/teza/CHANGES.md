# Šta revidirano izdanje menja u odnosu na odbranjeno

Poređenje: [`defended/`](defended/) prema [`latex/`](latex/). Brojevi odeljaka ispod su iz `latex/`. [`latex-sr/`](latex-sr/) je glavno izdanje i ima svoju strukturu (dole); brojevi su mu isti (zajednički `latex/data/` makroi).

`staro → novo`. Parovi oblika `a / b` su RX 9070 XT / RTX 5070.

## Ograničenje: podešavanja i scene ocenjivanja

- Oba izdanja (Ograničenja): skripte koje proveravaju podešavanja podrazumevano koriste scene ocenjivanja (`DEFAULT_SCENE`, `MOTION_SCENE`), pa im podešavanja mogu bolje odgovarati.

## SR: jezik i čitljivost (krug 18)

- `latex-sr/` (apstrakt, 1. do 6. glava, prilozi A i B): kraće i jasnije rečenice; inline postupak senki se svuda zove „senke inline“; tvrdnje i brojevi su isti.

## Senke, cela rekonstrukcija, rezolucija merenja

- `latex-sr/` (5.1): prosek odnosa AMD / NVIDIA računat je po prolazima od bar 0,05 ms.
- `latex-sr/` (5.3, 5.8): šta praćene senke donose prema mapama senki (FLIP i neto cena).
- `latex-sr/` (5.5, 5.8): cela rekonstrukcija bez TAA 1,02 / 1,00 ms (novi makroi `\perfReconAll*`, `tools/gen_perf_tables.py`).
- `latex-sr/` (tabele 5.4 i 5.5, zaključak): rezolucija merenja broja zraka i polovine rezolucije (u zaključku i filtra na globalnom osvetljenju) nije zabeležena.
- `latex-sr/`, Prilog C: revizija `815d6ea9` je na grani `skynet/frost-thesis-motion`, ne na glavnoj.
- `latex-sr/`, Glava 5: nešto manje slike cene, SSAO/RTAO, FLIP grafik i scena kretanja, da kraj glave ne prelazi na novu stranu.

## EN: senke, cela rekonstrukcija, rezolucija merenja

- EN 4. i 5. poglavlje, Prilog C: kao u SR (prosek odnosa po prolazima, senke prema mapama senki, cela rekonstrukcija, nezabeležena rezolucija, grana revizije `815d6ea9`); nema novih brojeva.

## EN 4.11 i 5.1: vreme grafičkog procesora

- EN 4.11 (odgovor 1) i 5.1: kao u SR, rečeno da je to vreme grafičkog procesora, a ne broj slika u sekundi; nema novih brojeva.

## Filter na refleksijama, legenda slika konusa, prelom

- Oba izdanja: odgovor 4, zaključak i EN 4. poglavlje pišu „prostorni filter“ uz temporalnu akumulaciju (SVGF je oboje); legenda slika konusa kaže da je snimljena verzija pratila i hrapave piksele (ne zbog `max_roughness`); u EN 4. poglavlju filter na refleksijama bira susede i po svetlini.
- Prelom bez kratkih poslednjih strana (`latex-sr/` 4. glava i prilog C, `latex/` zaključak): kraće rečenice u 4.5.3 i EN zaključku, niži dijagram TAA, oznake ispod slika konusa.

## Vreme grafičkog procesora, redosled Glave 5, sitnice

- Oba izdanja: rečenice o 60 slika u sekundi (sažetak, 5.1, odgovor 1, zaključak) kažu da je to vreme grafičkog procesora; vreme centralnog procesora nije mereno.
- `latex-sr/`, Glava 5: redosled prati istraživačka pitanja (cena, dva postupka za senke, poređenje sa zamenama u prostoru ekrana, broj zraka, uklanjanje šuma, polovina rezolucije, kretanje, odgovori). 5.5 prvo daje celu rekonstrukciju, pa sam prostorni filter, pa refleksije.
- Sitnice: filter na refleksijama bira susede i po svetlini; dva izvora zauzetosti na AMD imenovana; „Po svemu sudeći“ izbačeno uz izmeren dobitak; u EN spisku skraćenica DXR, RTAO i SDF; srpski sažetak u EN izdanju ima decimalni zarez.

## Jasniji odlomci u glavama 2 i 4 i prilozima

- `latex-sr/`: uvod tabele u 2.5 više ne tvrdi da su svi postupci samo približni; stohastičke senke (4.4) u tri pasusa; redosled prolaza (4.2) kraće; Control i mape neprozirnosti jasnije; imena iz koda izbačena iz 4.3; „glavni prolaz“ je svuda „prolaz unapred“; Prilog B bez opisa alata.
- Oba izdanja: legenda slike hijerarhije i opis filtra na dijagramu usklađeni sa tekstom; bez razloga o 1,46 ms za asinhroni red; poreklo broja 0,088 ms upisano u zapis merenja.

## Legende grafika, kraj glave 4 i jedna rečenica u Ograničenjima (EN)

- `latex/`: legende Slika 4.2 i 4.5 imaju crne uzorke linija (kao i krive) i poravnate su levo; poslednji pasus i preporuke na kraju glave 4 počinju na novoj strani; u 5.2 rečenica o zaklanjanju odsjaja i svetla neba napisana razumljivije, isto značenje.

## Slike refleksija čitljive u štampi

- `latex-sr/`: nova slika u 4.4 (bafer refleksija, ogledalski zrak prema zraku u konusu); legenda Slike sa i bez refleksija skraćena.
- Oba izdanja: SSR i praćeni bafer su isečeni i sa navedenom gamom (2,5 i 0,5); slike konusa isečene i posvetljene (0,6); Prilog C navodi reviziju slika konusa (`650cc54`, prate i hrapave piksele).

## Zaključak, sažetak i kratki odgovori

- Oba izdanja: Zaključak odgovara i na pitanja 3 do 5 i pominje merenje u kretanju; sažeci (sva tri) imaju rečenicu o kretanju. Sažetak u `latex-sr/` je na nekoliko mesta skraćen da ostane na jednoj strani.
- Oba izdanja, kratki odgovori: 2 navodi FLIP prema zamenama u prostoru ekrana; 3 vreme slike za drugi zrak (3,51 na 3,85 ms); 4 prvo celu rekonstrukciju (mera šuma 41,7 na 1,5), pa sam prostorni filter.
- Oba izdanja, Ograničenja: uvodna rečenica pre ograničenja implementacije; pasus o odsjaju skraćen.

## Slika rekonstrukcije, poređenje sa zamenama i rasipanje cena

- Oba izdanja: slika 2 zraka po pikselu / rekonstrukcija / referenca (`fig:denoise-compare`) pokazuje uvećan i posvetljen isečak (x2, gama 0.5) u tri kolone, da se šum vidi i u štampi; potpis navodi da su isključeni filter i akumulacija globalnog osvetljenja i TAA. U `latex-sr/` (5.5) je nova.
- `latex-sr/`: obe slike screen-space naspram RT i pasus uz njih premešteni iz priloga A u 5.6.
- Oba izdanja: tabela cene po efektu ima kolonu rasipanja po kartici (`tools/gen_perf_tables.py`): za ukupne vrednosti raspon pet pokretanja, za razlike rasponi sabrani kvadratno; nije interval poverenja.

## Spisak skraćenica na jednoj strani

- Oba izdanja: spisak staje na jednu stranu (nešto gušći prored).
- EN: kao SR, samo skraćenice sa kratkim razvojem; rečnik pojmova (à-trous, bindless, blue noise, radiance i dr.) izostavljen, pošto ih objašnjava ili koristi sam tekst; uz penumbra i blue noise dodato kratko objašnjenje u 3.

## Verzije programa u Prilogu C (SR, po vlasniku)

- Spisak razlika merene i trenutne verzije (3.6) i pojedinosti o pragovima po tehnikama (3.5) preneti u Prilog C; oznake revizija ostaju samo tamo. U 3.5 ostaje šta je prag i kako je dobijen.
- Ograničenja ponovljena u glavama 3 i 4 rečena jednom. Brojevi su isti.

## Reč „engine” i zaostajanje slike (po vlasniku)

- Srpsko izdanje: „mašina” za iscrtavanje → „engine” (muški rod); „na jednoj mašini” (3.5) → „na jednom računaru”. Rečnik usklađen.
- Mera „kašnjenje” → „zaostajanje slike” (Tabela 3.4, 5.5, tekst, rečnik); uz prvo pominjanje, u oba izdanja, da to nije vreme slike.
- 5.7 (EN: odeljak o kretanju): utisak autora o artefaktima pri pomeranju kamere, kao utisak jednog posmatrača.

## Četiri dopune po odgovorima autora

- Oba izdanja, uvod (cilj rada): zašto sopstvena mašina; tvrdnja o neuronskim postupcima svedena na ono što podržavaju radovi iz 2.5.
- Metodologija, scena: zašto Sponza i gde je slabija.
- Kraj glave o realizaciji: podešavanje postupaka i filtra, uz agente zasnovane na LLM.
- Dalji pravci: automatizovana optimizacija (nije ispitana). Skraćenica LLM; dve stavke literature pomerene po redosledu navođenja.

## Mere kretanja: ponovljeno merenje (skup `m4`, endzin `815d6ea9`, RX 9060 XT)

- Oba izdanja: tabela kretanja (i po tačkama rute u `latex/`), pragovi i rasipanje, filter na refleksijama iz dva poravnata pokretanja. `staro → novo` (staro: RX 9070 XT, sa pomerajem): sve RT FLIP 0,173 → 0,134, JOD 4,81 → 6,84; raster FLIP 0,362 → 0,329, JOD 3,05 → 4,45; RT GI FLIP 0,208 → 0,170; prag tFLIP 0,020 → 0,0001, kašnjenja 0,031 → 0,0001.
- Vraćen zaključak o redosledu samo za vrh tabele (sve RT, RT GI, SSGI) i o tome koji postupci imaju najveće kašnjenje. Nije vraćen zaključak o vrsti kretanja.
- Filter na refleksijama: bez/sa FLIP 0,1336/0,1340, PSNR 27,74/27,68, SSIM 0,846/0,841; ne popravlja sliku. Arm bez filtra se poklapa sa `quality-motion` all-RT (RG2 #126).

## Pitanja za odbranu (provera kao ispitivač)

- Oba izdanja, slika 1.1: rasterizacija nema „istu konstantnu vrednost na svakoj površini”, nego svetlost neba iz slike okruženja (`render.ibl`, uključeno), koja zavisi od orijentacije i materijala površine i ne zna da li se nebo vidi. Isto u `latex/` 3.x i 4.x i u `latex-sr/` 4.x („flat/constant ambient”).
- Oba izdanja, 3.x (referenca): referenca ima više odbijanja, GI u realnom vremenu jedno; udeo te razlike nije posebno meren.
- `latex/`, kao već u `latex-sr/`: scena ima oko 262 hiljade trouglova; filter nije poređen sa NRD; jednakost dva postupka za senke važi samo za mirnu sliku.

## Mere kretanja: pomeraj od jedne slike rute (Snowstorm-Engine #642)

- Oba izdanja: slike tehnika u pokretu snimljene su jednu sliku rute posle referentne. To sada piše uz tabelu kretanja, filter na refleksijama i rasipanje.
- Oba izdanja: uklonjeni zaključci iz tih brojeva (redosled tehnika po FLIP, tFLIP i JOD, najveće kašnjenje pri obrtanju smera, korelacija FLIP u pokretu i mirno, poređenje senki po tFLIP, ,,filter ne pomaže refleksijama'').
- Isti nedostatak ima tabela kretanja u `defended/`, koja se ne menja.

## Realizacija 4.1 do 4.4: provera prema programu (`b253f916`)

- Oba izdanja: šum za pravce zraka senki računa se u programu (interleaved gradient noise pomeren zlatnim presekom) i samo podražava spatiotemporal blue noise; nije unapred pripremljen. Globalno osvetljenje zamenjuje samo difuzni deo ambijentalnog člana.

## Merena verzija u diskusiji i ograničenjima (#180, #182, #183)

- Srpsko izdanje, 5.1: uz cene refleksija i za cene AO piše da važe za merene verzije, a zrak AO staje kod prvog pogotka „u merenoj verziji”; 3.x to vezuje za sve merene verzije.
- Oba izdanja, ograničenja (SR 6.2, `latex/` 5.2): zaklanjanje odsjaja iz slike okruženja opisano je u prošlom vremenu, kao ponašanje merene verzije.
- Srpsko izdanje, 4.1: uklonjena pogrešna uputnica na odeljak o alatima uz menjanje podešavanja.

## Englesko izdanje: dva čitanja celog teksta (#182, #185)

- 4.7: poređenje po osvetljenim pikselima više ne kaže da se rezultat sa zracima „jedva menja”: menja se 29.51 → 26.68 dB, mnogo manje od rasterizacije (16.69 → 24.27 dB).
- 2: izbor upita zraka upućuje na odeljak 1.2, ne na graf iscrtavanja.
- 4.2: jaz među karticama koji se smanjuje je relativni (odnos vremena).
- 3.4: senkama dovoljan je obilazak do prvog pogotka (`first-hit`, ranije `any-hit`); 0,088 ms je poskupljenje prema jednom broju zajedničkom za sva svetla.
- Potpisi tabela objašnjavaju zvezdicu (4.2: zbir tri à-trous iteracije) i „No spec.” (4.8); u 4.10 je navedeno koji su brojevi talasa wave32, a koji wave64.

## Englesko izdanje: slike za crno-belu štampu (#181)

- Tamni renderi su posvetljeni, a neki i isečeni ili uvećani (`tools/gen_en_print_figures.py`, Slika 1.1 kao u srpskom izdanju); potpisi navode gamu i isečak.
- Slika okluzije dobila je treći panel: razlika bez AO i sa njim, pojačana šest puta.
- Vrednosti 6,2 (AO) i 11,8 nivoa (refleksije) u potpisima vezane su za širi isečak od prikazanog.

## Srpsko izdanje: spojeni kratki pasusi (#175)

- Samo prelom pasusa i redosled rečenica u glavama 2 do 6; tvrdnje i brojevi nisu menjani.

## Usklađivanje sa programom `df4dc095`

- Oba izdanja: trenutna verzija kod AO traži najbliži pogodak (merena je stajala kod prvog), TLAS gradi bez čekanja na grafičku karticu i uz globalno osvetljenje zaklanja odsjaj iz slike okruženja. Ništa od toga nije mereno; brojevi ostaju vezani za svoje revizije.

## Postupak merenja: alati i keš programa za senčenje

- Oba izdanja: skripte za broj zraka, rezoluciju i filter nisu deo mašine za iscrtavanje, nego stoje uz tekst rada (`teza/tools`) i pozivaju njene alate.
- `latex/` 4: uklonjena je tvrdnja da se keš programa za senčenje briše pre svakog merenja na grafičkoj kartici; nijedna merna skripta to ne radi i nije zapisano da je rađeno.

## Prolaz stohastičkih senki i usklađivanje engleskog izdanja (#170 do #172)

- Oba izdanja: senke sa zrakom za svako svetlo prate se unutar prolaza unapred, a stohastičke u zasebnom prolazu (`RTShadow`) pre njega; G-bafer (dubina i normala) zajednički je za sve signale filtra; ponovljeno objašnjenje zašto se stohastičke senke ne odsecaju zamenjeno je uputom na odeljak o senkama.
- `latex/`: tvrdnje usklađene sa srpskim izdanjem i programom. Sažetak i zaključak navode jednu scenu, izvor brojeva kvaliteta (RX 9070 XT, tri gledišta) i da je stohastički postupak eksperimentalan; nemerena objašnjenja označena su kao verovatna; ograničenja su dopunjena.

## Uklanjanje šuma i TAA: provera prema programu (`b253f916`)

- Oba izdanja: odsecanje istorije prema susedima ne važi za stohastičke senke (isključeno po podrazumevanim podešavanjima); kod refleksija težina nove vrednosti prestaje da opada posle 20 slika, a ne 32.
- `latex/` 3: temporalni koraci proveravaju samo dubinu (ne i normalu), a u TAA je i ta provera isključena; varijansa je drugi momenat minus kvadrat prvog; težina po udaljenosti pogotka postoji za AO i refleksije; filter stohastičkih senki ima i drugu instancu za odsjaj; vektori kretanja obuhvataju i pomeranje objekata.

## Literatura: provera unosa

- Oba izdanja: unosi su upoređeni sa zapisom izdavača (DOI) ili samim dokumentom; dodati su tom, broj, strane i izdavač gde postoje, a veb-izvorima i dokumentima na vebu adresa i pun datum pristupa. Spisak, redosled i ključevi citata su isti; spisak je za stranu duži.
- Ispravljeno: naslov Möller i Trumbore je `Ray-Triangle`, a ne `Ray/Triangle`; Karis (2014) `High-Quality`; kod ReSTIR GI puna imena autora; uz P.910 stoji izdanje 10/2023; stara adresa članka o RDNA4 vodila je na naslovnu stranu sajta.

## Stohastička varijanta senki

- `latex/` 3 je i dalje opisivao raniji oblik (jedan zbirni udeo vidljivosti). Merena verzija računa difuzno direktno svetlo sa senkama, bez boje površine, i udeo nezaklonjenog odsjaja; tekst i potpis slike `fig:shadow-denoise-ab` (prikazuje crveni kanal tog svetla) su ispravljeni prema programu u reviziji `b253f916`.
- Oba izdanja: u toj varijanti prolaz unapred na difuznom delu izostavlja činilac $1-F$ iz jednačine modela materijala.

## Sažetak: zamene u prostoru ekrana

- Sažetak (oba izdanja, u `latex/` i srpski) odgovara i na drugu polovinu drugog istraživačkog pitanja: prema zamenama u prostoru ekrana prednost praćenja zraka velika je kod globalnog osvetljenja, a mala kod refleksija i okluzije. U `latex-sr/` je sažetak uz to malo skraćen, da ostane na jednoj strani.
- Isto poređenje navodi i zaključak (`latex-sr/` 6.1, `latex/` 5.1).

## Dva broja bez izvora

- Potpisi slika AO (`fig:ao-composited`, `fig:ssvsrt-ao`), oba izdanja: uklonjeni 2,4 nivoa (cela slika) i 3,8 / 8,8 nivoa (dva snimka iste konfiguracije / dva postupka). 2,4 i 3,8 postoje samo u porukama commit-a, bez fajla ili izlaza alata; 8,8 bez 3,8 ne govori ništa.

## Dve šeme u glavama 2 i 3

- Glava 2: šema zraka za četiri efekta u četiri panela (senke, AO, refleksija, GI), u oba izdanja.
- Metodologija (`latex-sr/` 3.4, `latex/` 4.1): tok merenja cene i kvaliteta mirne slike. U `latex-sr/` je iz teksta izbačeno ono što kaže potpis slike.
- Obe su crtane u TikZ-u. Novih brojeva i tvrdnji o merenjima nema.
- Kraj glave 2 (`latex-sr/`) malo je skraćen, bez promene tvrdnji, da poslednji redovi ne ostanu sami na strani.

## Model materijala i granice reference

- Glava 2 (pregled) daje model materijala prolaza unapred jednačinom, sa parametrima prema Karisu (2013, nova stavka literature). Četiri postojeće stavke (Cook-Torrance, GGX, Smith, Schlick) sada se prvo navode tu.
- Ograničenje: referentni program za praćenje putanja nije potvrđen nezavisnim programom.
- Ispravljena tvrdnja da referenca koristi isti model površine kao senčenje u realnom vremenu: $D$, $F$ i $F_0$ su isti, ali difuzni deo nema činilac $1-F$, a $G$ je Smithov oblik korelisan po visini. Uticaj na razliku prema referenci nije meren.

## Manje ponavljanja (treći krug čitanja)

- Ono što je tekst govorio više puta ostaje na mestu gde je čitaocu potrebno, a drugde je skraćeno ili zamenjeno upućivanjem: cene i mane dva postupka za senke, mape neprozirnosti, BLAS/TLAS, „množi se bojom površine”, šta nije zabeleženo, definicije mera kretanja, zaključak.
- Odeljak „Pojednostavljenja implementacije” (`sec:uslovi`) izbrisan je u oba izdanja: ponavljao je glavu o realizaciji i ograničenja iz zaključka. Jedino novo u njemu („u svim merenjima senke su meke”) prešlo je u odeljak o konfiguracijama u `latex-sr/`.
- Novih brojeva i tvrdnji nema.

## Čitljivost glave 3 (metodologija) i zapis merenja

- Ono što je zapisnik merenja (opcije komandne linije, varijanta SSIM, 200. slika, rezolucija prozora, model ekrana za JOD, revizije) premešteno je u `latex-sr/` prilog C, „Zapis merenja” (tabela i dva pasusa), a u `latex/` u novi prilog A. Sve ograde su zadržane; glava 3 jednom rečenicom navodi šta nije zabeleženo.
- Rečenica o Debug verziji kaže šta ona usporava: procesor. U engine-u `b253f916` programi za senčenje se optimizuju u svakoj verziji (`-Od` samo uz `render.shaders.debug`), a `validation.gpu` je podrazumevano isključen. Uticaj na vremena nije meren.
- Razlika merene i trenutne verzije objašnjena je na jednom mestu (kraj odeljka 3.6); drugde je kratka napomena sa upućivanjem.
- Popravke trećeg čitanja: prelivanje registara ograničeno na RX 9070 XT; 5.2 i 5.7 se više ne suprotstavljaju oko kretanja; pasus o `GIDenoise.comp` pre „Ograničenja” u prilogu B.

## Srpsko izdanje: struktura

| `latex/` | `latex-sr/` |
|---|---|
| 1 Uvod | 1 Uvod (bez 1.2) |
| 2 Pregled, 1.2 | 2 Pregled literature; 1.2 posle 2.3 |
| 4.1, 3.7, 3.8, 3.9 | 3 Metodologija istraživanja |
| 3.1 do 3.6 | 4 Realizacija |
| 4.2 do 4.8 | 5 Rezultati i diskusija |
| 5 Zaključak | 6 Zaključak i dalji pravci |
| 4.9, 4.10 | prilozi A i B |

- Tekst je premešten; novi su uvodni pasusi glava i priloga, pasus o strukturi rada i upućivanja.
- Literatura ima iste stavke, redom citiranja u ovom izdanju (`latex-sr/chapters/99-literatura.tex`).
- Sažetak i uvod su napisani iznova, jednostavnijim jezikom. Uvod ima pet istraživačkih pitanja i tri ključna doprinosa (ranije pet), a tri „odgovora protivna intuiciji” nisu više u uvodu (nalazi su u glavi 5 i prilogu B). Sažetak navodi da su FLIP i PSNR sa RX 9070 XT i da je stohastički postupak za senke eksperimentalan.
- Sažetak: 8.99 / 6.15 ms je ceo frejm sa sva četiri efekta, a sami efekti su 6.62 / 4.84 ms. Isto u redu „ukupno” tabele u zaključku. Isto je ispravljeno u `latex/` (dole); [`defended/`](defended/) i dalje piše da sva četiri efekta koštaju 8.62 / 6.01 ms i ne menja se.
- Glava 4, odeljci 4.1 do 4.3 napisani iznova (kraće rečenice, pojmovi objašnjeni pri prvom pominjanju). Ispravke prema engine-u (`638503a3`): funkcije `ResolveHit` i `ShadeSurfaceHit` koriste samo refleksije i GI, ne sva četiri efekta (alfa test nad istom tabelom koriste sva četiri); upit zraka vraća dva cela broja i baricentrične koordinate, ne tri cela broja. Isto u `latex/` (dole).
- Glava 3 (metodologija) je napisana iznova. Novo: tabela pitanja i merenja, tabela konfiguracija, dijagram toka merenja, odeljak o ponovljivosti (medijana 5 pokretanja, sabiranje rasipanja) i ograničenja zaključaka. Ispravljeno: stohastički postupak za senke u svakom pikselu šalje `render.shadows.rays` (podrazumevano 4) zraka ka nasumično izabranim svetlima, a ne obrađuje jedno svetlo po pikselu. Sažetak, uvod i glava 4 nisu menjani.
- Glava 4 posle prvog čitanja (engine `638503a3`): meke senke su podrazumevane, dva zraka po svetlu; tabela prolaza usklađena sa izmerenim frejmom (`CameraDepthPrepass`, `Sky`, `Editor`; `Compare` i `Metrics` nisu u njemu); slabljenje AO po rastojanju je približno, jer zrak staje kod prvog nađenog preseka; granica između dva postupka za senke nije merena (poređeni su samo sa pet svetala), a kod stohastičkog od broja svetala ne zavisi broj zraka, dok izbor svetla prolazi kroz sva; šav isključenog odsecanja ne postoji u merenoj postavci, mera stabilnosti ne vidi razmazivanje; asinhroni red je meren na trećoj kartici (RX 9060 XT). Demodulacija boje površine nije odstupanje od SVGF (rad to radi isto), pa su odstupanja tri, i u `latex/` 3.9.
- Glava 4: slike senki, AO i refleksija imaju varijante za crno-belu štampu (`tools/sr_print_figures.py`: isečak, uvećanje, posvetljenje; isto za obe polovine para).

## Srpsko izdanje: skraćena glava 4

Realizacija: sa 18 na 11 strana; ceo PDF sa 66 na 60. Glave 2 do 5 sada 36 strana, glave 1 do 6 41, prilozi 6. `latex/` nije menjan.

- Novi prilog C: podešavanja `render.*` iz glave 4, sa početnim vrednostima u `638503a3`. Iz teksta su uklonjena ta imena, osim nekoliko potrebnih čitaocu.
- Izbačene slike: konus meke senke, signal stohastičkih senki pre i posle filtra, polulopta AO, pravac odraza i konus, međurezultat refleksija sa dve širine konusa, polulopta GI, tri à-trous iteracije, vektori kretanja. Ostalih devet slika ima kraće potpise.
- Dve nove šeme u oba izdanja (TikZ): mapa senki i zrak senke u preseku (`fig:shadowmap`, pregled literature) i jedan korak TAA (`fig:taa`). Položaji pomeraja kamere su Haltonov niz (2, 3), 16 članova, kao u mašini.
- Izbačena dva listinga (AO, težine à-trous filtra); ostaje listing zraka senke.
- Izbačeno iz teksta: biblioteke (EnTT, volk, Vulkan Memory Allocator, spirv-reflect, ImGui), slojevi izvornog koda, pomoćne ekstenzije, zašto se mekoća na slici podešava uglom sunca a ne poluprečnikom izvora (i zatamnjenje od širokog konusa), formula širine polusenke i njenih 36 piksela, imena prolaza stohastičkih senki, finoća detalja refleksija (srednja razlika susednih piksela), SSGI bez hardverske podrške, prozori varijanse 7×7, izbor najbliže dubine za vektore kretanja u TAA, iznosi srednjeg i najvećeg pomeraja.
- Zauzeće registara prostornog filtra (58 naspram 191) premešteno u prilog B.

## Srpsko izdanje: grafikoni i pregled slika i tabela

- Glava 5: dva nova grafikona iz sačuvanih merenja (`tools/gen_perf_plots.py`): cena efekata i oba postupka za senke na obe kartice (zamenjuje tabelu dva postupka za senke) i postupci poređani po FLIP (isti podaci kao tabela kvaliteta).
- Uklonjeno: crtež puta od pogotka do površine, tabele protočne obrade i upita zraka, broja zraka i doprinosa filtra. Ono što tekst nije imao prešlo je u tekst ili u kolonu tabele parametara efekata. Tabela prolaza je u prilogu B.
- GI slike su posvetljene radi štampe; prolazi u prilogu poređani po vremenu na RX 9070 XT.
- Literatura: datum pristupa je `\accessed{2026}`, što u srpskom izdanju daje „pristupljeno 2026.“.

## Srpsko izdanje: glava 5 po drugom čitanju

- Zaključak o broju zraka: isplativa su dva (ne jedan), jer drugi zrak popravlja PSNR i FLIP iznad praga, a preporuka 2 to prati. Lista preporuka traži dva zraka samo za globalno osvetljenje (broj zraka meren je samo za njega), a polovinu rezolucije za njega i AO.
- Uklonjeno: merenje filtra senki po rezolucijama (odnosi 0,66 do 2,66) i pasus o ceni nerazmotane petlje po karticama (bez brojeva); preporuka o proveri na svakoj kartici sada važi samo za postupak za senke.
- Nezavisnost cene stohastičkog postupka od broja svetala navedena je kao očekivanje iz konstrukcije, ne kao merenje.
- Dodato: neto priroda cena senki, razlike praćenja zraka i zamena u prostoru ekrana (FLIP 0,198, 0,0069, 0,0027), glavni rezultat u 5.8.

## Srpsko izdanje: glava 3 posle drugog čitanja

- 3.2: praćene senke idu u korist kvaliteta, a na štetu cene, jer senče svih pet uključenih svetala, a mape senki tri. Brojevi 15,69 dB i 0,349 su navedeni kao dobici nad rasterom.
- 3.5: promene ocena kod konfiguracija sa prostornim filtrom sadrže dejstvo ispravke, pa ne ulaze u prag.

## Izvor novih brojeva

- **Vremena GPU** (`tools/gen_perf_tables.py`): osnovne vrednosti iz engine revizije `7e63037`, snimljene na `b253f916`.
- **Registri** (`tools/gen_shader_tables.py`): NVIDIA `202d77d2`, AMD `463f7028`.
- **Kvalitet slike, kretanje, sweep-ovi i renderovane slike:** iz odbranjenog izdanja, osim gde piše drugačije.

## Naslovna, sažetak, skraćenice

- Naslovna: „revidirano izdanje, uz doprinos AI agenata”.
- Sažetak (oba jezika): odbranjeno kaže da se kartice ne slažu oko najskupljeg efekta (senke / globalno osvetljenje); sada su na obe senke, na RTX 5070 izjednačene sa globalnim osvetljenjem. Razilaženje ostaje kod izbora strategije za senke. Brojevi u sažetku: ceo frejm 8.62 / 6.01 → 8.99 / 6.15 ms; inline senke na RTX 5070 jeftinije 2.5 → 2.2 puta. „Podrazumevana putanja” senki je sada „inline putanja”, ovde i u glavama 3 do 5.
- Skraćenice: SSIM poredi lokalnu osvetljenost, kontrast i strukturu.

## 1 Uvod

- 1.4: prednost stohastičkih senki na 9070 XT 0.590 → 0.555 ms; inline na RTX 5070 jeftinije 2.5 → 2.2 puta.
- Jasnoća: 1.1, 1.2, 1.3, 1.4.

## 2 Pregled

- 2.4: ReSTIR postoji u engine-u kao eksperimentalna GI opcija, isključena i van merenja (tabela `tab:postojeca`, ranije samo budući rad). Lumen je kompletan sistem, ReSTIR način ponovne upotrebe uzoraka.
- 2.2: raspon odnosa AMD/NVIDIA po prolazima (`+gi`) 0.64 do 1.81 → 0.58 do 2.20 (ovde, u 4.1 i 4.2). Prolaz ulazi u poređenje samo ako na obe kartice traje bar 0.05 ms (ranije: bar na jednoj).
- Jasnoća: 2.1, 2.2, 2.3, 2.5.

## 3 Implementacija

- 3.2: trošak asinhronog reda (+0.675 ms, +4.1%) vezan za RX 9060 XT. Uz FXAA i TAA postoji i DLAA; `tab:framegraph` ga navodi pod `Upscale`. Broj prolaza (22) dolazi iz makroa.
- 3.3: preuređena strelica na slici `fig:hitresolve`; slika `fig:omm` regenerisana.
- 3.4.1: senke se prate za svako uključeno svetlo, do četiri direkciona. Raster mapa je jedina opcija bez RT (ranije „fallback”). Novo: `render.shadow.directionals` (podrazumevano 1, još do tri u atlasu), `ShadowMasked` za cutout materijale, sekundarna direkciona svetla ne ulaze u GI, refleksije, path tracer, disk sunca ni ambijent. Precrtan ugao θ/2 na `fig:shadow`.
- 3.4.3: pikseli sa hrapavošću od `render.reflections.max_roughness` (0.8) naviše se ne prate; BC5 normal mape, Z se rekonstruiše. Nov opis `fig:refl-onoff`: tamnije, toplije zlato umesto „metalnog sjaja”; prepoznatljiv odraz čistog ogledalskog zraka stiže u konačnu sliku samo kao slab spekular. Precrtan konus na `fig:refl`.
- 3.4.4: uklonjena tvrdnja da je GI najskuplji efekat. Nov opis `fig:gi-onoff`: bez GI ambijentalni član puni senke, sa GI zatvoreni delovi su tamniji (ranije „color bleeding i fill”).
- 3.7, `tab:tooling`: zaštitnih alata sa baseline-om 4 → 5 (`shader-stats` sada jeste); novi `speed-tune` i `pt-convergence`; dopunjeni opisi; LPIPS i HDR-FLIP se ne gejtuju.
- 3.8: path tracer radi NEE ka suncu, tačkastim i spot svetlima i, uz MIS, ka nebu (ranije samo sunce). Uzorkovanje je beli šum, opciono Owen-scrambled Sobol (`render.pathtrace.sampler`).
- Jasnoća: 3.1, 3.2 do 3.4, 3.5 (SVGF više nije „standardni” filter), 3.6, 3.9.
- Ispravljen broj zraka (3.9): stohastičke senke prate četiri zraka po pikselu, ne jedan („jedno svetlo po pikselu”), a senke ukupno do deset.
- Senke (3.1, 3.4.1): inline zrak se prati za svako uključeno svetlo u svakom pikselu, podrazumevano po dva zraka po svetlu (ne „jednom po svetlu po pikselu”).
- 3.4.1: stohastički lanac radi podrazumevano u punoj rezoluciji (ne pola); 4.3 poredi dva postupka na pet svetala ove scene, ne meri tačku preseka.
- 3.9: prostorni SVGF filter rade GI, AO i stohastičke senke; inline senke nemaju denoiser, samo temporalni resolve. Dijagram `fig:svgf` i natpis usklađeni (stohastičke senke: puna rezolucija, 3 iteracije).

## 4 Analiza

### 4.1 Metodologija

- Novi pasus o revizijama engine-a: poređenje vremena sa ocenom kvaliteta spaja različite revizije.
- Rezolucija merenja vremena 1915×1064 → 1920×1080.
- Doprinos tehnike senki 0.65 → 0.66 dB (baseline kvaliteta).
- Jasnoća: ostatak 4.1 (SSIM opisan kao u skraćenicama).

### 4.2 Cena po efektu

- **Zaključak obrnut:** kartice se slažu da su senke najskuplje i AO najjeftiniji. Na RTX 5070 senke i GI su nerazdvojive (ranije: GI najskuplji, a nerazdvojive senke i refleksije). Na 9070 XT u šumu su refleksije i GI (razlika 0.032 ms).
- Sva četiri efekta zajedno 6.37 / 4.68 → 6.62 / 4.84 ms (uvod glave 4, 4.2, 5.1).
- Razlika među nerazdvojivim efektima na RTX 5070 0.097 → 0.113 ms.
- Natpis `fig:ladder`: razmak među karticama 0.93 → 1.06 ms na `rt-off`, 2.61 → 2.84 ms na `+gi`.
- Refleksije više nisu jedini efekat u punoj rezoluciji: to su i senke. Uklonjena procena „oko 1.1 ms” za ukinuti à-trous refleksija (ovde i u 4.6).

| Tabela `tab:cena`, ms | 9070 XT | RTX 5070 |
|---|---|---|
| bez RT | 2.254 → 2.375 | 1.325 → 1.319 |
| senke | 2.247 → 2.292 | 1.300 → 1.526 |
| AO | 0.716 → 0.859 | 0.716 → 0.775 |
| refleksije | 1.553 → 1.749 | 1.203 → 1.121 |
| GI | 1.851 → 1.717 | 1.467 → 1.413 |
| ceo frejm `+gi` | 8.620 → 8.991 | 6.010 → 6.155 |
| SSAO | 0.440 → 0.505 | 0.418 → 0.336 |
| SSR | 0.584 → 0.513 | 0.593 → 0.462 |
| SSGI | 0.743 → 0.763 | 0.626 → 0.920 |

| Tabela `tab:pass-cost`, ms | 9070 XT | RTX 5070 |
|---|---|---|
| `Forward` | 4.415 → 4.534 | 2.436 → 2.553 |
| `Reflection` | 1.495 → 1.475 | 1.129 → 1.116 |
| `GI` | 1.077 → 1.069 | 0.740 → 0.721 |
| `GIDenoise*` | 0.329 → 0.333 | 0.318 → 0.313 |
| `AODenoise*` | 0.329 → 0.333 | 0.309 → 0.308 |
| `AO` | 0.169 → 0.172 | 0.198 → 0.203 |
| `DepthNormal` | 0.141 → 0.146 | 0.211 → 0.251 |
| `TemporalResolve` | 0.102 → 0.203 | 0.091 → 0.092 |

| Brojevi u tekstu | staro → novo |
|---|---|
| screen-space je jeftiniji, puta | „dva do tri” → 1.5 do 3.4 |
| rast `Forward` sa senkama (i u 4.10), ms | 3.551 → 3.522 |
| povraćaj raster senki, ms | 1.179 → 1.027 |
| neto po prolazima, ms | 2.372 → 2.494 |
| ostatak, ms | 0.125 → 0.203 |
| odnos AMD/NVIDIA na `shadows`, `+gi` | 1.71 → 1.64, 1.43 → 1.46 |
| isti odnos, samo RT deo i frejm bez RT | 1.36 → 1.37, 1.70 → 1.80 |
| prosečan odnos, prolazi koji prate i ostali | 1.36 i 1.04 → 1.36 i 1.17 |
| pad odnosa kroz à-trous prolaze | 1.40→0.71 → 1.48→0.70 (GI), 1.48→0.72 (AO) |
| pad od prvog do trećeg prolaza, GI i AO | 0.51 → 0.48 |
| rasipanje `rt-off`, AMD i NVIDIA | 12.7% i 2.1% → 14.5% i 0.5% |
| rasipanje susednih stepenika | ispod 3.5% → najviše 3.4% |
| `GIDenoise0` i `GIDenoise2`, AMD | 0.133 i 0.089 → 0.134 i 0.090 |
| isto, NVIDIA | 0.095 i 0.127 → 0.091 i 0.129 |

- Slike `fig:ladder` i `fig:vendor-ratio`: novi podaci; `fig:vendor-ratio` ima jedan prolaz manje (`Editor`, ispod praga od 0.05 ms na 9070 XT), a natpis navodi prag i `TemporalResolve` kao najveći odnos. Novo: vreme `TemporalResolve` kroz pet konfiguracija lestvice (0.150 do 0.225 ms na 9070 XT, 0.088 do 0.092 ms na RTX 5070), uzrok nije utvrđen.
- GI menja sliku za 23.9 → 24.4 nivoa (`tools/image_diffs.py`). Novi opis gde se vide AO (šupljine: lišće, nabori zastava, spojevi) i GI (svetlo pod lukovima i na podu uz rubove zastava, ranije bojenje kamena od zastava).

### 4.3 do 4.6

- 4.3, `tab:shadow-strategy` i `fig:shadow-strategy`: inline 2.247 / 1.300 → 2.292 / 1.526 ms; stohastička 1.657 / 3.259 → 1.737 / 3.340 ms; prednost stohastičke na AMD-u 1.4 → 1.3 puta, inline na NVIDIA-i 2.5 → 2.2 puta.
- 4.6: prolazi `GIDenoise` 0.329 / 0.318 → 0.333 / 0.313 ms. Razlika celog frejma sa i bez denoisera 0.07 → 0.16 ms (3.69 → 3.85 ms, `tools/raycount_denoise_results.json`, starija revizija; ranije opisana kao šum).
- 4.6, `fig:gi-denoise-ab`: ulaz je signal sa dva zraka (ranije „jedan”).
- Jasnoća: 4.3, 4.4, 4.5, 4.6.

### 4.7 do 4.9

- 4.7: screen-space promašuje ono što je van ekrana ili zaklonjeno (ranije „disocclusion”). Slika `fig:rt-vs-ss` pomerena bliže prvom pominjanju.
- 4.7: SSGI je tačniji od rastera, ali ima veće rasipanje po pogledima (ranije: tehnike sa indirektnim svetlom su i ujednačenije).
- 4.7: medijana SSAO 255 → 254; RT AO ostaje 255 (merenje sa `fig:ssvsrt-ao` slika).
- 4.7, `fig:tradeoff`: svaki efekat ima po tačku za obe kartice iz novih vremena. Natpis više ne kaže da su cene slične, nego da im je raspon mnogo uži od raspona dobitaka. Cena RT prema screen-space metodu 1.6 do 2.7 → 1.5 do 3.4 puta: AO 1.63 / 1.71 → 1.70 / 2.31, refleksije 2.66 / 2.03 → 3.41 / 2.42, GI 2.49 / 2.34 → 2.25 / 1.54. Dobitak FLIP isti.
- 4.8: u `fig:sponza-motion` vide se tri od četiri rotirajuća objekta; BMFR protokol se „koristi” (ranije „uspostavljen”).
- 4.9: razlike među karticama iste, ali sada piše da potiču iz dve revizije (`188818ee` i `f92e4e56`), sa različitim podrazumevanim filterom stohastičkih senki i prozorom snimanja.

### 4.10 Zauzetost šejdera

- **Ograničenje zauzetošću:** `DefaultLit.frag` je jedini takav na 9070 XT; na RTX 5070 su svi šejderi iz tabele ispod 48 warp-ova (ranije: isti jedini šejder na obe kartice).
- Kuvanih šejdera 47 → 48; donja granica VGPR u ravnom delu 59 → 58 (baseline zauzetosti).
- Ispravljene netačne tvrdnje o broju zraka (4.2 i 4.3): AO ne prati najviše zraka po pikselu nego pola zraka po pikselu slike (senke do deset); stohastički postupak prati četiri zraka, ne jedan.
- Diskusija o dva postupka za senke prepisana prema vremenima po prolazima, kao u srpskom izdanju. Odnosi 1.02 / 0.47 / 1.20 / 0.65 opisani su kao količnik treće i prve iteracije.

## 5 Zaključak

- Ograničenja: uz brojeve zraka navedena su i četiri zraka po pikselu za stohastičke senke.
- 5.1: ista izmena kao u 4.2 i 4.10 (slaganje oko senki, izjednačenje na RTX 5070, zauzetost samo za 9070 XT). Vremena po efektu, ukupno i bez RT kao u `tab:cena`, sva četiri efekta kao u 4.2, strategije za senke i denoiser kao u 4.3 i 4.6.
- 5.3, **budući rad prepisan:** ReSTIR ostaje za direktno svetlo; ReSTIR GI postoji kao eksperiment koji po beleškama engine-a meri lošije; naučeni upscaler postoji bez istreniranog modela, naučeni denoiser ne postoji; deljeni denoiser već skalira jezgro senki prema udaljenosti zaklona.
- Jasnoća: 5.1, 5.2.

## Literatura

31 stavka kao i ranije, redosled usklađen sa redosledom citiranja. Ispravljene: `ikkala2024kdop` (autori i naslov), `nvidia_ada` (V2.01, 2022 → V2.02, 2023), `schied2018asvgf` (naziv zbornika), URL-ovi za `nvidia_rtxgi`, `epic_lumen`, `nvidia_nrd`.

## Glava 2 i literatura: dopune srodnih radova

- `latex-sr/`, glava 2: napisana iznova i proširena. Nova su poređenja proizvođačkih uputstava za upit zraka, jedino nađeno poređenje dva načina na RX 9070 XT (blog, nerecenziran, ukazuje da AMD vremena upita zraka ne moraju da važe za protočnu obradu), objavljena vremena po efektu i po filtru (Tabela filtara), srodne studije i iskazana praznina. Ponovljeni odeljak o izboru upita zraka spojen je sa odeljkom o Vulkanu. Dodata je mapa senki sa PCF filtriranjem (pasus i red tabele).
- `latex/`, glava 2: kratak odeljak „Related measurements and studies” i rečenica o mapi senki.
- 15 novih stavki literature u oba izdanja (ukupno 46).

## Prelom

Natpisi tabela imaju razmak iznad tabele.

## Glava 4 srpskog izdanja, 4.4 do 4.6

Ispravljene tvrdnje (engine 638503a3, čitano iz koda, bez pokretanja):
- Stohastičke senke: 4 uzorka po pikselu (`render.shadows.rays`), svaki bira jedno svetlo, u punoj rezoluciji (`render.shadows.scale` 1,0), ne pola. Filtriraju se difuzna direktna svetlost bez albeda i udeo vidljivog odsjaja, ne jedan odnos vidljivosti. Dijagram filtera usklađen.
- Disokluzija: temporalni korak filtera proverava samo dubinu (ne i normalu); TAA ima proveru dubine, ali je podrazumevano isključena (`render.taa.depth_reject` 0) i oslanja se na odsecanje prema susedima.
- Piksel sa manje od 4 slike istorije uzima veću od temporalne i prostorne varijanse, ne samo prostornu.

- Listing `lst:atrous`, težina po dubini: član sa `dzdx` ne postoji u engine-u; razlika linearne dubine deli se dubinom piksela i množi konstantom (`GIDenoise.comp.hlsl`). Isti pogrešan red bio je i u `latex/` (stariji od ovog teksta) i ispravljen je u oba izdanja.
- Nerazmotana petlja u `GIDenoise.comp` je petlja po redovima mreže 5x5, ne po iteracijama (svaka iteracija je zaseban prolaz).
- Upit zraka vraća i rastojanje do pogotka (tekst i crtež `fig:hitresolve`).
- Varijansa je drugi momenat umanjen za kvadrat prvog.

Englesko izdanje menjano je samo u redu listinga.

## Glava 5, odeljci 5.1 do 5.4 (samo srpsko izdanje)

- Ispravljeno: ambijentalna okluzija ne prati najviše zraka po pikselu (0,5 naspram do 10 za inline senke); Tabela brojeva zraka po efektu je iz podrazumevanih CVar vrednosti.
- Ispravljeno: stohastičke senke prate četiri zraka po pikselu, ne jedan (engine `b253f916`, `render.shadows.rays`).
- Dodato: poređenje sa objavljenim merenjima (Control, PICA PICA), pretnja validnosti za upit zraka na AMD (Evolve, AMD), ograničenja po pitanju.
- Objašnjenje razlike kod senki prepisano prema vremenima po prolazima: kartice se razilaze u filtriranju, ne u praćenju; stohastički postupak ima dva lanca filtera. Novi makroi `perfStoch*` (`gen_perf_tables.py`).

## Glava 5, odeljci 5.5 do 5.8 i prilozi (samo srpsko izdanje)

- Napisani iznova sa rezultatom, diskusijom i ograničenjima. Novi odeljak 5.8: odgovori na pet istraživačkih pitanja, preporuke i pretnje valjanosti.
- Ispravljeno: odmotavanje petlje à-trous. Mašina petlju ostavlja neodmotanu da bi trošila manje registara (tekst je tvrdio suprotno).
- Ublaženo: kod filtra na refleksijama samo je promena SSIM veća od praga ponovljivosti; FLIP i PSNR su unutar njega.
- Uklonjena tvrdnja da je redosled tFLIP po postupcima predvideo proksi treperenja (proksi je meren samo sa filtrom i bez njega).
- Dodato poređenje cene filtra sa objavljenim (SVGF, NRD).

## Asinhroni red i redosled prolaza (SR 4.1, EN pogl. 3)

- Uklonjeno 1,1%: poruka engine commit-a 44a85e2d kaže "of frame", a opis CVar-a `render.async_compute` iz istog commit-a "of raster work"; sama analiza nije sačuvana. Umesto toga: 91% proračuna i 1,46 ms rasterizacije (engine 9a336660).
- 0,2% od novog redosleda izmereno je na RX 9070 XT (RG2 3c36f32), a +0,675 ms asinhronog reda na RX 9060 XT (engine 44a85e2d); obe kartice su sada imenovane.
- +0,675 ms je asinhroni red i novi redosled zajedno prema oba isključena; oba merenja raspoređivanja su sada u zapisu merenja (SR C.2, EN A.1), a njihova rezolucija nije zabeležena.

## Glava 6 (samo srpsko izdanje)

- Napisana iznova, kraća: zaključak sa kratkim odgovorima (potpuni su u 5.8), ograničenja, dalji pravci. Tabela „Rezime izmerenih rezultata” je izbačena, jer su njeni brojevi u glavi 5.
- Ispravke prema glavama 4 i 5: postupak za senčenje pogotka dele samo refleksije i GI (ne sva četiri efekta); isti kod za uklanjanje šuma koriste AO, refleksije, GI i stohastičke senke. Izbačena tvrdnja da meke senke nisu fizički tačne senke od površinskih izvora, jer 4. glava navodi istu polusenku kao referenca.

## Sažetak, uvod i spisak skraćenica posle prvog čitanja (samo srpsko izdanje)

- Poređenje senki navodi šta se poredi: 5 svetala, po 2 zraka ka svakom (10 po pikselu) naspram 4. Obe kartice sada u ms (1,737 / 2,292 i 3,340 / 1,526), ranije jedna u ms, druga kao odnos.
- Sažetak navodi i cenu i dobit filtriranja šuma i pune rezolucije (6,7% i 54%, iz glave 5).
- Slika 1.1: isečene i jednako posvetljene verzije istih snimaka (`tools/gen_teaser_print.py`).
- Dodate adrese koda i modela Sponza; uklonjene godine uz RTX i RDNA2 (bez izvora).

## Sažetak, uvod i spisak skraćenica posle drugog čitanja (samo srpsko izdanje)

- Sažetak navodi cenu filtra globalnog osvetljenja (0,333 / 0,313 ms, `perf-macros.tex`) i da kod refleksija SVGF spaja samo prethodne slike.
- Praćenje putanja objašnjeno u sažetku i 1.1. Spisak skraćenica dobio srpska objašnjenja; uklonjene stavke koje se u radu ne koriste (disokluzija, tonemap).
- Uvod scenu više ne zove „zatvorenom” (atrijum je otvoren ka nebu, Slika 1.1).

## Glava 5 i prilozi po prvom čitanju (samo srpsko izdanje)

- 5.7: postupak merenja kretanja opisan u celini (ruta 27,82 m, 2 m/s, 835 slika; četiri tačke po dve slike; kašnjenje je FLIP prema mirnoj slici istog postupka; skala JOD). Izvor: `Scripts/quality-motion.py` i `sponza-bench.json`, engine `638503a3`.
- Tabela polovine rezolucije je iz zasebnog, ranijeg pokretanja (RG2 `04f953a`), zato je frejm 8,67 ms, a ne 8,99 ms.
- Uklonjen savet da se vreme za rekonstrukciju prvo da temporalnoj akumulaciji: nijedno merenje ne razdvaja njen doprinos od TAA.
- Prilog B: broj talasa je gornja granica, a ne izmerena cena; rast glavnog prolaza od 3,522 ms obuhvata praćenje zraka i mogući uticaj manje zauzetosti, a njihovi udeli nisu mereni. Izostavljena rečenica o `NeuralConv.comp`, koji nije na putanji iscrtavanja.
- Broj zraka: 5.3, 5.8 i preporuke sada kažu isto (isplativ je jedan, podrazumevano se prate dva).
- Slike za štampu (`tools/gen_sr_print_figures.py`): posvetljenje (gama 0,4), invertovane slike okluzije.

## Glava 3 posle prvog čitanja

- Ispravljeno: „jedan ili dva zraka po pikselu” nije važilo za senke. Inline senke: 1 ili 2 zraka po svetlu (do 10 sa 5 svetala), stohastičke 4; AO i GI 2, refleksije 1.
- Ispravljeno (oba izdanja): prag ponovljivosti kvaliteta. RT AO koristi izmenjeni prostorni filtar, a inline RT senke ne, pa je pet konfiguracija: raster, SSAO, SSR, RT refleksije, RT senke (inline). FLIP 0,0024 (SSAO) i PSNR 0,06 dB (RT refleksije) ostaju, SSIM je 0,0033 (RT senke) umesto 0,0022 (quality-baseline pre i posle engine 1fab18e7). Ista lista u `repeatability_floors.py`.
- Izvor za RTX 5070 (oba izdanja): NVIDIA-in whitepaper o Blackwell arhitekturi, Tabela 6 (stranica proizvoda nema propusnost ni broj SM); dodata generacija RT jezgara.
- Dodato: uslov zaustavljanja referentnog path tracera (najmanje 400 slika, provera na 16 slika, prag 0,0005, najviše 3000; `quality-bench.py`, `QualityCapturePass`).
- Uklonjeno: „ista generacija proizvodnog procesa i susedna mesta u ponudi” (bez izvora). Dodate reference za specifikacije kartica i model Sponza.
- Slika referentnog path tracera posvetljena za štampu (gama 0,5, `gen_print_variants.py`).

## Srpsko izdanje: skraćena glava 5

Engleski i odbranjeni tekst nisu menjani. Brojevi nisu menjani.

- U priloge: tabela vremena po prolazima (prilog B), slike samih rezultata okluzije i refleksija (prilog A).
- Izostavljene slike: lestvica, galerija međurezultata, odnos AMD / NVIDIA po prolazu, grafik dva postupka za senke, šum sa 1 i 8 zraka, sirovo GI u dve rezolucije, sirov signal/rekonstrukcija/referenca, FLIP sa rasponom po gledištima, cena naspram dobitka, scena sa kretanjem.
- Izostavljena tabela: kašnjenje i tFLIP po tački rute (ostaje zaključak o obrtanju i mirovanju).
- Izostavljeno iz teksta: spisak glavnih nalaza na početku glave; ostatak razlike po prolazima kod senki; nestabilnost prolaza TemporalResolve; detalji ogleda sa jezgrom i korakom filtra (ostaje zaključak o rezoluciji); mera hrapavosti po broju zraka; procena stohastičkog postupka bez spekularnog lanca i uloga takta; ponovljivost mere hrapavosti i razlike sirovih slika po pikselu; poređenje cene filtra sa SVGF i NRD; rasipanje susednih prečki; medijane izolovane okluzije i raspon FLIP po gledištima; tFLIP po tačkama rute.

## Glava 2: rasterizacija, SAH i Slika 2.3 (oba jezika)

- Rasterizacija lako računa emitovanu svetlost i direktnu svetlost **bez senki**; ranije „emitovanu i direktnu”.
- Heuristika površine: iz površine kutija potomaka i broja trouglova procenjuje očekivani broj testova i bira najjeftiniju podelu (Wald 2007, nova stavka literature); ranije „retko ulazi u obe kutije”.
- Slika 2.3: naslovi kolona kažu ko vodi petlju obilaska; ranije je „upit zraka” stajao samo uz AMD, a koriste ga obe kartice.
- Samo srpsko izdanje: kod Voorhuisa navedeno šta je urađeno za refleksije (preslikavanje i filtriranje geometrije iz odraza, prema sažetku rada).

## Srpsko izdanje: slika poređenja sa referencom (5.6)

Engleski i odbranjeni tekst nisu menjani. Brojevi iz tabela nisu menjani.

- Nova slika: rasterizacija, sva četiri efekta i referenca, ispod prve dve mape greške FLIP (`tools/gen_flip_compare.py`, `--check` u `check_thesis.py`). FLIP prikazanih slika (atrijum): 0,383 i 0,082; u tabeli (tri gledišta) 0,435 i 0,086.
- Uklonjene: slika zamena u prostoru ekrana naspram praćenja zraka (glava 5) i posebna slika reference (glava 3, sada deo nove slike). Sastavljena slika zamena u prostoru ekrana više nije prikazana; njene ocene su u tabeli kvaliteta, a okluzija i refleksije u prilogu A. Posvetljena kopija reference i `gen_print_variants.py` uklonjeni.

## Srpska glava 4 po drugom čitanju

Brojevi merenja nisu menjani.

- Slika 4.2 (srpska varijanta): tamno je neprozirno i u teksturi i u mikrotrouglovima, nepoznati su šrafirani.
- Slika 4.6: treći panel, razlika bez AO i sa njim, pojačana šest puta. Slike 4.5 do 4.7 dobile oznake ispod panela.
- Uklonjeno: pasus o rastojanju do zaklona kao težini filtera (isključena mogućnost), rečenica o širini konusa refleksija, prag od 0,10 ms.
- Rečeno šta nije mereno: ubrzanje od mapa neprozirnosti, cena ponovne izgradnje TLAS-a. Bez tvrdnje da RDNA4 hardver podržava mape.
- Literatura (oba izdanja): Cook i Torrance, Walter i dr. (GGX), Smith, Schlick.

## Srpsko izdanje: skraćene glave 2 i 3 i spisak skraćenica

Engleski i odbranjeni tekst nisu menjani. Nijedan citat ni makro nije izgubljen.

- Izostavljene slike: dvonivoska struktura TLAS/BLAS (ostaju brojevi 29 instanci i 26 BLAS u rečenici), tok merenja cene i kvaliteta (ostaje u tekstu odeljka 3.4).
- Izostavljene tabele: objavljena vremena filtara (ostaju SVGF oko 10 ms i NRD REBLUR 2,55 ms), srodne studije (ostaje u tekstu), alati (ostaje pasus), revizije (ostaju četiri revizije u pasusu).
- Izostavljena vremena iz literature: PICA PICA na predserijskoj Turing kartici, njene senke sa dva i četiri uzorka (2,98 i 5,89 ms) i refleksije na toj kartici (1,45 ms); Lumen refleksije (1,76 i 1,79 ms); ostala vremena filtara iz izostavljene tabele; broj trouglova i zraka uz ReSTIR.
- Glava 3: spisak mera spojen sa tabelom mera; iz pragova ponovljivosti izostavljeno od koje konfiguracije potiče koji prag; pojednostavljenja sažeta.
- Ograničenja zaključaka su na jednom mestu, u 6.2: uklonjen drugi spisak iz 3.8, „Pretnje valjanosti” iz 5.8 i ponovljene rečenice iz 5.1 i 5.6.
- Spisak skraćenica: samo skraćenice koje tekst koristi, po jedan red. Izostavljeni pojmovi (à-trous, bindless, blue noise, disokluzija, G-bafer, kašnjenje, penumbra, radijansa, reprojekcija, visokofrekventna energija, Vulkan, wave, zauzetost) i nekorišćene LDS, RIS, spp; dodate CU, SM, PCF, SAH.

## Englesko izdanje: netačne tvrdnje u glavi analize (`latex/chapters/04-analiza.tex`, `01-uvod.tex`, `03-implementacija.tex`)

Ispravke prema srpskom izdanju. Brojevi nisu menjani.

- Filtar na refleksijama: samo je promena SSIM veća od praga; ranije „sve tri mere” i „štetan”.
- tFLIP: uklonjeno da je redosled predvideo proksi treperenja i da potvrđuje prostorni filtar.
- Uklonjen savet da se vreme za rekonstrukciju prvo da temporalnoj akumulaciji.
- Rast prolaza `Forward` obuhvata praćenje zraka i uticaj manje zauzetosti; udeli nisu mereni.
- Slika SSAO naspram RT AO: oba nalaze okluziju na spojevima i u lišću, RT izrazitije u lišću i naborima; uklonjeni svodovi.
- Uklonjeno „ista generacija proizvodnog procesa i susedna mesta u ponudi” (bez izvora).
- Petlja koja ostaje nerazmotana je po redovima mreže 5x5, ne spoljna petlja à-trous iteracija.
- Uz isplativ jedan zrak navedeno da mašina podrazumevano prati dva.

## Srpsko izdanje: jedan izraz za iscrtani kadar

- „Frejm” i „kadar” zamenjeni sa „slika”, a gde se misli na vreme, sa „vreme slike”. Brojevi i tvrdnje nisu menjani. Engleski i odbranjeni tekst nisu dirani.

## Srpsko izdanje: glava 3 po trećem čitanju

- Uz cenu i sličnost sa referencom navedena je treća mera: razlika uzastopnih slika (odeljak 3.4 i tabela mera), po definiciji iz 5.5.
- Navedeno je da su u svim merenjima senke meke (podrazumevano `render.shadow.soft = 1`; merne skripte ga ne menjaju).
- Proba sa lokalnim svetlima u pogotku refleksije više se ne opisuje kao merenje ovog rada (usklađeno sa 4.4.3).
- Treperenje mirne slike (3.4, tabela mera, 5.5): 200. i 201. slika iz dva odvojena pokretanja, sa istorijom obrisanom po učitavanju scene, a ne uzastopne slike jednog pokretanja. Brojevi nisu menjani.

## Srpska glava 5 po trećem čitanju

Brojevi merenja nisu menjani.

- 96% manje razlike susednih piksela pripisano je akumulaciji i filtru zajedno, ne samo filtru.
- Tabela broja zraka: navedeni referenca i gledište, i zašto se FLIP razlikuje od onog u tabeli kvaliteta.
- Uz razliku od 0,77 ms u oduzetom radu kod senki navedena su vremena iz kojih sledi.

## Zaključak (glava 6 SR, 5 EN) po prvom čitanju

- Samo srpsko izdanje: zaključak navodi kvalitet (FLIP 0,435 → 0,086, sam GI 0,139), brojeve uz broj zraka (kao odgovor 2 u 5.8: isplativa su dva, koliko mašina i prati), punu rezoluciju i prostorni filter GI sa vremenom. Izbačena tvrdnja da ReSTIR GI po beleškama mašine radi lošije.
- Oba izdanja: merenja kretanja koriste jednu putanju kamere, ne dve. ITU-T P.910 (10/2023, 7.8) preporučuje najmanje četiri različite vrste scena za testove sa gledaocima; ranije „četiri izvorne sekvence različite prostorne i vremenske složenosti”.

## Srpska glava 5 po četvrtom čitanju

Brojevi nisu menjani.

- 5.5: brojevi filtra na refleksijama mereni su pri kretanju kamere (`Sponza-Motion.world`, sva četiri efekta, prosek tačaka rute), a prag SSIM na mirnoj slici. „Ograničenja” više ne kažu da doprinos filtra pri kretanju nije mereno; to važi samo za globalno osvetljenje. `latex/` 4.x navodi isto uz taj par brojeva.
- 3.x i 5.7: tvrdnje da su sve dosadašnje ocene dobijene sa nepomičnom kamerom, i da su ocene filtra iz pogleda niz atrijum, izuzimaju taj par; 3.x navodi da za njega kartica nije zabeležena. `latex/` 4.x više ne tvrdi da je filtar na refleksijama meren na mirnoj slici.
- Preformulisano: najskuplji efekat na RTX 5070, „isto toliko zraka” kod GI, izbor postupka senki po kartici, mera tLP; iz opisa slike uklonjeno `render.debugview`.

## Englesko izdanje: broj zraka kao u srpskom

- `latex/` glave 1, 4 (pregled nalaza i odeljak o broju zraka) i 5: isplativa su dva zraka globalnog osvetljenja (drugi: +0,13 dB PSNR, -0,0037 FLIP, iznad praga), kao 5.3 i 5.8 u `latex-sr/`; ranije jedan. Brojevi merenja nisu menjani.
- `latex/` 4.x (filtar): pad razlike susednih piksela od 96% pripisan akumulaciji i filtru zajedno; 200. i 201. slika su iz dva odvojena pokretanja, a istorija se briše čim se scena učita.

## Zaključak po drugom čitanju (glava 6 SR)

Brojevi nisu menjani, samo su navedeni uz tvrdnje.

- 6.1: imenovana dva postupka za senke sa vremenima na obe kartice (makroi `perfShadow*`).
- 6.1 i 5.8 (odgovor 4): +54% za punu rezoluciju važi za GI i AO na RX 9070 XT; `latex/` 5 navodi karticu.
- 6.1: dobitak drugog zraka je sa RX 9070 XT i jednog pogleda.
- 6.2: na jednom pogledu mirne slike meren je filtar na globalnom osvetljenju, ne filtar uopšte; tri pogleda važe za mirnu sliku.
- 6.3: za DirectX 12 put prvo treba napisati (mašina radi samo preko Vulkana).

## Glava 4 po četvrtom čitanju

Brojevi merenja nisu menjani.

- SR 4.4.1: mape senki imaju, osim sunca i do tri usmerena svetla, i do dva tačkasta (šest prolaza po svetlu) i do četiri reflektorska (engine `638503a3`); ranije samo usmerena.
- SR 4.5.3 i `latex/` 3.x: spisak odstupanja od SVGF više nije naveden kao potpun. Dodato: 3 à-trous iteracije (refleksije 0) prema 5; istorija je izlaz temporalnog koraka, a ne prve iteracije filtra; disokluzija samo po dubini, bez normala i oznake mreže. Izbačena stavka o isključivom testu po varijansi.
- SR 4.2: dobit polovine rezolucije upućuje na 5.4, ne na 5.1.

## Glava 5 po petom čitanju

- 5.3 i 5.4: dobitak od više zraka i od pune rezolucije više se ne objašnjava samo filtrom (5.5: na mirnoj slici bez merljivog uticaja), nego verovatnim zajedničkim uticajem akumulacije, filtra i spajanja, uz napomenu da udeli nisu mereni. Isto u `latex/` 4.3 i 4.4.

## Sažetak, glava 1 i 5 posle čitanja (main `fa612ae`)

Brojevi merenja nisu menjani.

- SR sažetak: dodat odgovor na pitanje o broju zraka i ograničenje na jednu scenu; poslednja rečenica više ne tvrdi da je izbor jednog postupka za senke greška, nego da se jeftiniji ne može izabrati unapred za obe kartice.
- SR 5.7: razlika kašnjenja među tačkama rute navodi se za ovu rutu; umesto zabrane poređenja tačaka kaže se da razlika delom potiče od sadržaja ekrana.

## Sažetak, glava 1 i 5 posle četvrtog odnosno sedmog čitanja

Brojevi merenja nisu menjani.

- 5.3, 5.4, 5.5 i `latex/` 4.x: direktno osvetljenje više nije „(mnogo) jače“ od indirektnog (odnos nije meren, a 5.6 pokazuje da globalno osvetljenje najviše menja sliku); u 5.5 je uzrok naveden kao verovatan.
- SR 5.2, 6.3 i `latex/`: stohastičke senke se pri kretanju kamere razmazuju svuda, jer je odsecanje isključeno zbog crnog šava na preklopu dva svetla; ranije su greške vezane samo za preklop.
- SR sažetak i 5.8: preko dva zraka dobitak je „jedva merljiv“; zaključak o karticama: nijedan postupak za senke nije jeftiniji na obe.
- SR 5.6: navedene JOD ocene (4,81 prema 3,05). Skraćenice: dodat GPU.

## Sažetak i 3.4 posle petog odnosno osmog čitanja (samo srpsko izdanje)

Brojevi merenja nisu menjani.

- Sažetak: 0,333 / 0,313 ms je cena samo prostornog dela filtra SVGF za globalno osvetljenje, ne celog filtra.
- 3.4: merenje čeka da se vremena slika ujednače; uslov je (najduže − najkraće) / prosek ≤ 5% u poslednjih 30 slika (`SteadyStateDetector`), najduže 600 slika.

## Englesko izdanje: senke i konus refleksija u glavi 3

- 3.4.3: izbačen „faktor 275“ (odnos izmerenih 43,7 i 0,16 nivoa nije mera signala; 0,16 nijedna skripta ne računa). Ostaju obe izmerene vrednosti i pad visokofrekventne energije.
- Potpis `fig:shadow-vs-map`: odvajanje i razmazivanje kontaktnih senki urni ne vidi se na slici; upućuje na dugu ivicu senke na podu desno (oštra kod mape, meka kod zraka).

## Srpsko izdanje: glava 6 skraćena (PPK: zaključak 1 do 1,5 strana)

- 6.1: pasusi o broju zraka, polovini rezolucije i filtru spojeni; vrednosti po broju zraka (0,13 dB, 0,0037, 3,85 i 4,28 ms) i trajanje filtra ostaju u glavi 5.
- 6.1: vremena dva postupka za senke (5.2) zamenjena zaključkom ko je gde jeftiniji. 6.3: izbačena rečenica o objavljenim rezultatima za ReSTIR (glava 2).
- 6.2: izbačeno ponavljanje o TLAS-u i pregrupisavanju poslova (odeljci 4.1 i 2).

## Englesko izdanje: ispravke činjenica iz srpskog

Brojevi nisu menjani; `defended/` nije menjan.

- Sažetak (oba jezika) i tabela u glavi 5: 8.99 / 6.15 ms je ceo frejm, a sva četiri efekta koštaju 6.62 / 4.84 ms (makroi `perfFourEffects*`).
- Senčenje pogotka (`ShadeSurfaceHit`) koriste samo refleksije i GI; upit zraka vraća i rastojanje, ne samo tri broja (3.3, crtež `fig:hitresolve`, glava 5).
- 3.x: tabela prolaza dobila `CameraDepthPrepass`, `Sky` i `Editor`; `Compare` i `Metrics` samo pri poređenju.
- 3.4: mape senki imaju i do dva tačkasta i četiri reflektorska svetla; slabljenje AO po rastojanju je približno; proba lokalnih svetala u refleksijama nije merenje ovog rada; broj zraka (ne cena) ne zavisi od broja svetala; „below the materiality floor” uklonjeno.
- Granica između dva postupka za senke i nezavisnost cene od broja svetala navedene kao očekivanje, ne merenje.
- Uklonjeno: hardverska podrška RDNA4 za mape neprozirnosti, „physically accurate area shadows”, tvrdnja da ReSTIR GI po beleškama meri lošije, godine uz RTX i RDNA2, „indoor/interior” scena.
- Prostorni filtar: nalazi sa mirne slike i nemerenost pri kretanju važe za globalno osvetljenje; dobitak drugog zraka je sa RX 9070 XT i jednog pogleda.

## Provera citata prema izvorima (2026-12-27)

Obe verzije, osim gde piše drugačije.

- 1.1: tvrdnja da unapred izračunato osvetljenje ne prati pomeranje objekata dobila je izvor (Majercik i saradnici, DDGI); literatura je zato prenumerisana.
- 2.5 (`latex-sr/`): „SVGF uz praćenje putanja traje oko 10 ms” → sam filtar, bez praćenja putanja (rad SVGF meri samo rekonstrukciju).
- 2.3 (`latex-sr/`), 2.6 (`latex/`): NVIDIA ne preporučuje izričito upit zraka za jednolično senčenje, već upozorava da ga raznoliko senčenje usporava i tada preporučuje posebnu protočnu obradu.

## Kraj prvog kruga: čitanje celog teksta i pitanja za odbranu (2026-12-27)

- Prilog A (`latex/`, `latex-sr/`): brojevi poređenja kartica ostaju (oba skupa, `f92e4e56` i `188818ee`, starija su od ispravke varijanse i promene veličine Sunca); dodato da Tabela ocena potiče iz novije verzije i da zaključak o karticama važi za stariju.
- Ostale promene su samo u `latex-sr/`, osim `latex/` sažetka (ista mašinska obrada važi za vremena) i 2.6 („can slow”).
- Uvod: novo istraživačko pitanje 2 (koliko efekti popravljaju sliku), ostala prenumerisana; pitanje o broju zraka ograničeno na globalno osvetljenje; providnost, prelamanje i kaustike izričito van obima.
- 3: dodat broj trouglova scene (262 267, `Sponza.gltf`); Prilog A „poredi ocene”, ne „daje sve ocene”.
- 4: SSAO nema temporalni deo ni SVGF (tvrdnja „razlikuju se samo po signalu” bila je netačna); podešavanja SSAO/SSR/SSGI; zaseban spekularni lanac stohastičkih senki; NRD nije poređen.
- 5: jednakost kvaliteta dva postupka za senke važi samo za mirnu sliku i RX 9070 XT.
- 6 i sažetak: 54% označeno kao starije merenje; ograničenja rezolucije, memorije i vremena procesora; „istim kodom” važi za vremena.
- Prilog B: `GIDenoise` i `AODenoise` imaju po jedan red sa zbirom tri iteracije.

## Drugi krug: čitanje celog teksta 1 (2026-12-27)

- `latex-sr/`, 1: Slika 1.1 premeštena na vrh str. 2; naslov 1.3, uvodna rečenica i spisak doprinosa ostaju zajedno.
- 5.4 (i `latex/`): uklonjena nepotkrepljena tvrdnja da je polovina rezolucije najveća pojedinačna ušteda.
- Prilog A (i `latex/`): uklonjeno „bez ograde o kvalitetu”, jer poređenje kartica važi za stariju verziju mašine.
- `latex-sr/`: 54% u odgovoru 5 označeno kao starije merenje; „drajver” zamenjen sa „upravljački program”.

## Ograničenje broja svetala (`latex-sr/` 4.4, `latex/` 3; engine `638503a3`)

- Spisak svetala prima najviše 16 tačkastih, 16 reflektorskih i 4 usmerena (`LightingUniforms.hpp`); ostala mašina zanemaruje. Ranije nenavedeno, iako tekst stohastički postupak obrazlaže scenom sa stotinama izvora.
- U pogotku GI bira se među ukupno najviše 16 tačkastih i reflektorskih svetala (`RTHitLights.hpp`, `kRTHitMaxLights`).

## GPU run t2 (RX 9060 XT, 2026-12-27)

- Poglavlje o ponovljivosti (`latex-sr/` 3, `latex/` 4): tri snimanja istog programa razlikuju se (najveća minus najmanja ocena) najviše 0,00006 FLIP, 0,0011 dB i 0,0002 SSIM (15 snimaka, `638503a3`). Pragovi u tabeli ostaju. Izvor: [`gpu-runs/`](gpu-runs/).

## GPU run t3 (RX 9060 XT, 2026-12-28)

Obe verzije.

- Mere kretanja ne ponavljaju se između pokretanja (t2 i t3: do 0,021 FLIP, 0,020 tFLIP, 0,031 kašnjenja). Pragovi za tFLIP i kašnjenje u tabeli mera su to rasipanje (ranije „nije određen“).
- Odeljak o kretanju više ne rangira postupke po tFLIP; FLIP poredak na vrhu (sva četiri efekta, RT GI) isti je u sva tri merenja.
- Posle pregleda: rasipanje iz dva pokretanja nije gornja granica (isto pokretanje: 0,023 FLIP, 1,55 dB); zaključak o filtru refleksija ublažen na „verovatno“; uz tFLIP za senke navedeno da FLIP nije jednak u svim merenjima (razlika do 0,031).
- Podaci: [`gpu-runs/`](gpu-runs/). Slike run-a t3 nisu uvrštene.

## Merena i trenutna verzija (2026-12-27)

Obe verzije.

- Refleksije: merena verzija (`b253f916`) pratila je zrak u svakom pikselu; preskakanje hrapavih je iz `62c0351`. Cene refleksija važe za praćenje svih piksela. Preskočeni pikseli su na krajnjoj slici isti.
- Senke: u merenoj i slikanoj verziji mapa senki nije imala alfa test (`38a72c1`), a sekundarna usmerena svetla nisu imala senku (`7dce21a`, `96f705a`).
- Slika A.2 zamenjena snimcima iz GPU run-a t2 (RX 9060 XT, `638503a3`); brojevi iz `image_diffs.py`: skoro belo 9,0 → 18,7% i 0,0%, srednja vrednost 169,4/65,99 → 182,7/40,2.
- `gpu-runs/`: bez slika; u repozitorijum idu samo slike koje neko poglavlje koristi.

## Uslovi merenja (`latex-sr/` 3, `latex/` 4)

Obe verzije.

- JOD: ranije „ceo video sa referentnim“, odnosno bez opisa; skripta poredi četiri para uzastopnih slika (`standard_4k`, 60 sl/s) i uzima prosek.
- Vreme: 5 pokretanja je `--repeat 5` (podrazumevano 3); skripta pokreće Debug uz provere Vulkan interfejsa, a uz sačuvane vrednosti verzija nije zapisana.
- Kvalitet: snimak je 200. slika; rezolucija iscrtavanja nije zadata ni zabeležena.
- SSIM: ocene mirne slike odgovaraju sopstvenoj varijanti skripte (tri ocene preračunate iz sačuvanih slika); scikit-image daje 0,01 do 0,03 drugačije. SSIM kretanja nije proveren.
- Navedene revizije sačuvanih ocena i merenja; merenja broja zraka, rezolucije i filtra starija su od zadate rezolucije (`b253f916`).

## Senke pri kretanju (`latex-sr/` 5.2) i uvod glave 3 (`latex-sr/` 3)

Samo srpsko izdanje.

- 5.2: „mere to ne hvataju“ važilo je samo za FLIP. Kašnjenje (0,127 prema 0,120) i JOD (3,16 prema 3,22) su kod stohastičkih senki na ruti kamere malo lošiji (Tabela stabilnosti pod kretanjem).
- 3: uvod glave skraćen na jednu rečenicu.

## Zaključak: opseg poređenja kvaliteta dve kartice (`latex-sr/` 6)

Samo srpsko izdanje.

- 6.1: „Kvalitet slike na dva proizvođača praktično je isti” dobija „(poređen na starijoj verziji mašine)”, kao 5.8 i Prilog A.
- 6.2: „po jednu karticu od dva proizvođača”.

## Rezultati: opseg poređenja kvaliteta u uvodu glave (`latex-sr/` 5)

Samo srpsko izdanje.

- Uvod glave 5: „Kvalitet slike na dve kartice praktično je isti” važi „na starijoj verziji mašine”, kao 5.6, 5.8, 6.1 i Prilog A.

## Rezolucija 1920 × 1080 važi samo za vremena po efektu (`latex-sr/` Sažetak i 6)

Samo srpsko izdanje.

- Sažetak i 6.2 su tvrdili da su sva merenja na 1920 × 1080. Po 3.6 i Prilogu C rezolucija ocena kvaliteta i merenja broja zraka, rezolucije i filtra nije zabeležena. Obe rečenice sada imenuju samo vremena (cene) po efektu.

## Sitnice iz trećeg kruga čitanja (`latex-sr/` i `latex/` Prilog B)

- Prilog B (oba izdanja): 65536 / 1536 = 42,7 registara po niti, pa „oko 43”, ne „oko 42”.
- Samo srpsko, jasnoća: Sažetak („U odnosu na zamene”), 1.2 i Tabela 3.1 („za globalno osvetljenje”), 3.3 (uticaj zamene mapa senki; uputnica na broj zraka po efektu), 3.6 („Na tim površinama”), 4.4 i 4.5 (redosled i podmet rečenica), 6.1 („malo smanjuje”, 6,7%), 6.2 (protočna obrada za praćenje zraka), Prilog B (bez ponovljene fraze).

## Dva broja bez alata (`latex/` 4.2 i 4.4)

Samo englesko izdanje; srpsko ih nema.

- 4.2: uklonjeno „2,1 do 2,5 nivoa” (senke, AO, refleksije pojedinačno). Ne računa ga nijedna skripta, snimci nisu sačuvani, a potpis slike refleksija navodi 3,3 nivoa za celu sliku. Ostaje 24,4 za globalno osvetljenje (`tools/image_diffs.py`), uz upućivanje na 4.7.
- 4.4: uklonjeno „5,9” uz uključen TAA; snimak nije sačuvan.

## Rezolucija u tabeli alata (`latex/` 3.7)

Samo englesko izdanje; srpsko to ne tvrdi.

- Red `quality-bench` više ne navodi fiksiran `render.resolution`. Skripta ga fiksira od `c4a2f735` (2026-10-15), a ocene u tezi potiču iz `1fab18e7`, gde rezolucija snimka nije zabeležena (Prilog A, 4.1).

## Uvodi mera kretanja (`latex/` 4.8)

Samo englesko izdanje; srpsko to već ima. Brojevi i zaključci nisu menjani.

- Imenovane četiri tačke rute (dolly, strafe, reversal, parked), koje su se ranije pojavljivale tek u tabelama.
- Prva mera je nazvana tFLIP u tekstu; pasus o pomeraju pri snimanju premešten iza uvoda obe mere.
- „static control” zamenjeno opisom (mirna konvergirana slika istog programa); skala JOD (10 = bez vidljive razlike) dodata u potpis tabele.

## Provera dubine u TAA (`latex-sr/` 4, `latex/` 3)

- Uklonjeno obrazloženje da je provera isključena jer nijedan prag nije dao bolju ocenu ColorVideoVDP od slike bez provere. Proba iz razvoja (engine `2dbca76c`) snimljena je sa pomerajem od jedne slike (Snowstorm-Engine #642): `QualityCaptureEffect` čita `GetFrameViewInfo()` pre nego što ga `RenderSystem` postavi. Ostaje da je provera podrazumevano isključena (`render.taa.depth_reject` 0).

## Slika mape senki i zraka senki iz GPU run-a t5 (RX 9060 XT, 2026-12-29)

Obe verzije.

- Par `shadow_map`/`shadow_rt` zamenjen snimcima sa dve uključene baklje (engine `638503a3`, prozor 1280x720): mapa senki prima najviše dve tačkaste svetlosti, pa sada obe slike osvetljavaju isti izvori. Potpisi to kažu; zapis merenja navodi reviziju i karticu.
- Alfa test mapa senki u merenoj verziji više se ne odnosi na ovu sliku.
- Engleski potpis više ne tvrdi da su snimci bit za bit ponovljivi, niti da je duga ivica oštra kod mape, a meka kod zraka.

## Poređenje sa bilateralnim filtrom (oba izdanja)

- 4.5.2: tekst je najavljivao da bilateralni filter u glavi o rezultatima služi za poređenje, a takvog merenja nema; najava je izbačena.

## Provera brojeva i tvrdnji posle novih mera kretanja (oba izdanja)

- `latex/` 4, zauzetost: tekst je upućivao na rast prolaza `Forward` u Odeljku o ceni, kog tamo nema; rast (prema `rt-off`) je sada naveden na mestu.
- `latex/` 4, slika raspona FLIP: „razlike među zbijenim tačkama su stvarne” nije važilo za parove ispod praga 0,0024 (senke inline i stohastičke: 0,002).
- 4 (EN) i 5 (SR), cena: uz refleksije i AO i cena senki važi za merenu verziju, jer mape senki tada nisu radile alfa test (vreme `rt-off`).
- `latex-sr/` 3: uputnica na Tabelu mera stajala je uz „pet konfiguracija”, koje ta tabela ne navodi.

## Čitanje celog teksta posle prerade (EN)

- 1.1: rečenica je tvrdila da i AMD od RDNA2 ima fiksni hardver za obilazak BVH-a, suprotno odeljku 2.2; sada navodi samo testove zraka sa kutijom i trouglom.
- 4.8: „statična kamera skriva veći deo” → potcenjuje (kako kaže 4.6, bez merenja). 4.9: objašnjeno odakle 33 para.

## Poređenje srpskog i engleskog izdanja posle prerade (samo `latex/`)

- Uvod: među potpitanjima nije bilo pitanja o poboljšanju slike prema rasterizaciji i zamenama u prostoru ekrana, iako ga odgovori navode; broj zraka se odnosi na globalno osvetljenje.
- 2: preporuka AMD-a važi za DirectX i nijedna preporuka ne navodi merenja; autori objave o posebnoj protočnoj obradi nisu utvrdili uzrok; pretraga literature nije bila iscrpna.
- Zauzetost: „objašnjava deo razlike u ceni” je ublaženo u „može da objasni”, jer udeli nisu mereni.
- Ograničenja: uz više svetala, drugi hardver ili posebnu protočnu obradu mogu se promeniti i brojevi i redosled cena.

## Poreklo broja parova u Prilogu A (samo `latex-sr/`)

- Objašnjeno odakle 33 para pogleda i postupka (tabela ocena ima 10 postupaka, jedanaesti su stohastičke senke bez spekularnog lanca), kao u engleskom izdanju.

## Cena i dobitak po efektu; raspon mere FLIP (oba izdanja)

- 5.6 (EN 4): tabela sa vremenom efekta sa praćenjem zraka i zamene u prostoru ekrana na obe kartice i dobitkom FLIP (generiše `gen_perf_plots.py`).
- Tabela mera: FLIP ide od 0 (iste slike) do 1.

## Cene po efektima u odgovoru 1 i Ograničenja u tri pasusa

- Oba izdanja: odgovor na prvo potpitanje (SR 5.8, EN 4.11) navodi i vreme svakog od četiri efekta na obe kartice (isti makroi kao tabela cena).
- Samo `latex-sr/` (6.2): prvi pasus ograničenja podeljen na tri (gde zaključci ne moraju da važe / koliko se brojevima može verovati / šta nije mereno), bez novih tvrdnji i brojeva. EN nije deljen, jer bi porastao za stranu.

## Mere kretanja: skup `m6` (isti endzin `815d6ea9`, RX 9060 XT, 2026-12-31)

- Tabele i makroi kretanja u oba izdanja uzeti su iz `m6`, novog pokretanja celog merenja posle izmene alata; JOD je izračunat iz sačuvanih slika (ColorVideoVDP 0.5.8).
- `m4 → m6`: tFLIP se kod šest postupaka i u dve ćelije po tačkama rute menja za jedan na četvrtoj decimali; prag tFLIP 0,0001 → 0,0002 (po tački rute 0,0004 → 0,0008). FLIP, zaostajanje slike i JOD ispisuju se isto. Nijedan zaključak se ne menja.

## EN 4. poglavlje: tri nejasna mesta (čitanje celog teksta)

- Samo `latex/`: poređenje dva postupka za senke i ocena SSGI premešteni iza pasusa o skoro jednakim ocenama, pa „likewise“ i „in between“ imaju na šta da se odnose; upozorenje o referenci pri kretanju napisano jednostavnije; „would destroy“ (senke i refleksije u pola rezolucije, nije mereno) sada „would probably lose“, kao u SR. Bez novih brojeva.

## Čitanje SR izdanja (krug 19, prvo čitanje)

- Samo `latex-sr/`: izbačena rečenica u 5.7 o razlikama među tačkama rute (SR ne prikazuje brojeve po tačkama). Glava 6 staje na dve strane bez `\enlargethispage`, a red u C.2 više ne prelazi desnu marginu. Bez novih tvrdnji i brojeva.

## Engleski apstrakt u SR izdanju (R20-1)

- Samo `latex-sr/`: posle sažetka ista sadržina na engleskom, sa ključnim rečima, na svojoj strani. Brojevi su makroi iz `latex/data/`; bez novih tvrdnji. Uvodni deo dobija jednu stranu, glave ostaju na istim stranama.

## Krug 21 (strogo čitanje, štampa, ponavljanje po uputstvu)

- SR 5.2: razlika postupaka za senke potvrđena na ukupnom vremenu slike sa zbirnim rasipanjem (novi makroi `\perfFrame*` iz `gen_perf_tables.py`).
- SR i EN 5.5/4.x: filter na refleksijama u kretanju je po sve tri mere malo lošiji, više od ponovljivosti kretanja (ranije „ispod praga za mirnu sliku“, pogrešno merilo). SR: merene mape senki bez alfa testa navedene i uz dobitak senki.
- SR: polovina rezolucije i dva zraka izričito „na mirnoj slici“ (sažetak, 5.4, 5.6, 5.8, 6); mera šuma ne govori o blizini referenci; jedan redosled dodavanja efekata; Debug/Release u ograničenjima; „jedno merenje“ 6,7% izbačeno iz sažetka (ostaje u 5.5); uz AO preporuku geometrija izvan slike.
- README-ovi: putanja podmodula i opis alata.

## Krug 22 (čitalac van oblasti, slike i tekst, unutrašnje upute)

- SR: objašnjeno „senčenje“; kraće i jasnije rečenice (doprinos o senkama, 2.3, 3.7, 5.1, 5.2, 5.7); jedan naziv za TAA.
- SR 2.2: vreme po prolazima upućuje na tabelu u Prilogu B, ne na odeljak o ceni koji ga nema.
- SR i EN: iz opisa slike sirovih refleksija izbačen „pod“ (nije u isečku); tačniji uputi na pragove kretanja i poređenje kartica; pojačanje razlike kod slike refleksija (tri puta); odnos vremena AMD / NVIDIA opada iako razlika raste; cena senki u tabeli je neto. Bez novih merenja.
