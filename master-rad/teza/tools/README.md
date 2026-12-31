# Alati za generisanje slika i brojeva u tezi

Svaka renderovana slika u `latex/figures/` i svaki izmereni broj u glavama o realizaciji i rezultatima dolazi odavde ili
iz benchmark skripti endzina. Nista se ne crta rucno i nista se ne prepisuje iz screenshot-a.

## Zavisnosti

Skripte uvoze `Scripts/quality-bench.py` i `Scripts/perf-bench.py` iz `../../Snowstorm-Engine`, pa
traze inicijalizovan submodule i **build-ovan** `Snowstorm-Runtime` (i `Snowstorm-Editor` za
perf merenja):

```
cmake --build ../../Snowstorm-Engine/build --config Debug
```

Zavisnost ide samo u jednom smeru: teza zna za endzin, endzin ne zna za tezu. Zato ove skripte zive
ovde a ne u `Snowstorm-Engine/Scripts/`.

Traze pravi GPU (Vulkan), pa se ne mogu pokrenuti na CI-ju.

## Ceo GPU run jednom komandom

| Skripta | GPU | Sta radi |
|---|---|---|
| `run_gpu.ps1` | da | azurira klon, build-uje endzin (prvi put ga i konfigurise), greje kes sejdera jednim prolazom `quality-bench.py` ciji se ishod zanemaruje, snima quality baseline-e i pokrece merne skripte i `thesis_shots.py`, zatim iz novih snimaka pravi slike za stampu i poredjenje (`sr_print_figures.py`, `gen_sr_print_figures.py`, `gen_en_print_figures.py`, `gen_flip_compare.py`, tim redom); staje na prvom neuspelom koraku, a tek kad svi prodju commit-uje i gura rezultate na granu `thesis-gpu-run` u oba repozitorijuma. Sme da se pokrene ponovo. `stride_sweep.py` ne pokrece |
| `motion_run.py [--out DIR] [--unit IME \| --units]` | da | ponovljeno merenje kretanja posle greske snimanja (endzin #642); SkyNet-ov runner iz njega uzima `pin` i `gate` i jedinice vodi sam; na endzinu sa commita iz `motion_engine.txt` (jedan red, pun commit od 40 znakova; bez fajla nema merenja), sa ispravkom #645 i CVar `camera.path.start_frame`, posle build-a i zagrevanja sejdera. Jedinice: `gate` (provera poravnanja: `raster` bez AA, kadar N u pokretu naspram zamrznutog N u granicama ponovljivosti mirne slike, a zamrznuti N+1 van njih), pa `run1/<tehnika>`, `run1/reflections`, `run2/...`. Zavrsena jedinica se preskace; drugi commit endzina i pala provera se odbijaju (izlaz 3 za palu proveru). Rezultati i 8-bitne slike koje se ocenjuju (PNG) idu u `--out` (podrazumevano `gpu-runs/motion-<commit>/`); nista se ne instalira niti gura, osnovne vrednosti endzina se ne pisu, PNG se ne commit-uje |
| `motion_jod.py <folder>` | ne | kolona JOD za zavrsen skup iz `motion_run.py`: `colorvideovdp()` endzina nad istim PNG slikama, upisan u `cvvdpJod` i `cvvdpPerProbe`. Trazi ColorVideoVDP v0.5.8 (torch; izmereno 1,25 GB radne memorije, 2,4 s po paru kadrova na 16 niti CPU) |
| `ddgi_run.py [--out DIR] [--unit IME \| --units]` | da | cena i kvalitet mreže proba (`render.ddgi`), zasebna studija na endzinu sa commita iz `ddgi_engine.txt` (noviji od onog na kom su tabele teze, pa se brojevi navode sa karticom i commitom i ne porede sa tabelama). Jedinica `cost`: ms po prolazu, `+gi` iz `perf-bench.py` bez i sa probama, 5 naizmeničnih parova posle po jednog odbačenog zagrevanja. Jedinica `quality`: FLIP, PSNR i SSIM prema svežoj referenci na tri pogleda, `rtgi` i `all-rt` bez i sa probama, `rtgi` dvaput (rasipanje). Traži Debug `Snowstorm-Editor` i `Snowstorm-Runtime`; prekida ako prekidač nema efekta (FLIP `rtgi` prema `rtgi`+probe mora biti veći od trostrukog rasipanja i od 1e-4). Rezultati u `gpu-runs/ddgi-<commit>/` |
| `specocc_run.py [--out DIR] [--unit IME \| --units]` | da | cena i kvalitet zaklanjanja odsjaja okoline globalnim osvetljenjem (endzin #607), na endzinu sa commita iz `specocc_engine.txt`, zasebna studija kao `ddgi_run.py`. Endzin nema prekidac, pa strana bez zaklanjanja koristi isti izvrsni fajl sa jednom naredbom u `DefaultLit.frag.hlsl` pretvorenom u komentar; fajl se vraca posle svakog pokretanja. Jedinica `cost`: ms po prolazu, `+gi`, 5 naizmenicnih parova. Jedinica `quality`: FLIP, PSNR i SSIM prema svezoj referenci na tri pogleda, `rtgi`, `ssgi` i `all-rt` sa i bez, `rtgi` dvaput (rasipanje); prekida ako se izmena ne vidi ni na jednom pogledu. Trazi Debug `Snowstorm-Editor` i `Snowstorm-Runtime`. Rezultati u `gpu-runs/specocc-<commit>/` |

```
powershell -ExecutionPolicy Bypass -File master-rad/teza/tools/run_gpu.ps1
```

## Skripte

Generatori se dele na one koji traze GPU (snimci i sweep-ovi) i one koji samo citaju vec
committovane baseline-e, pa se izvrsavaju svuda.

| Skripta | GPU | Sta proizvodi |
|---|---|---|
| `thesis_shots.py` | da | 33 snimka u `latex/figures/`: teaser, senke (mapa/RT, tvrde/meke), refleksije (bez/SSR/RT), GI (bez/sa, polovicna/puna rezolucija), path-traced referenca, deset `render.debugview` rezima, screen-space naspram RT parovi i `Sponza-Motion` scena. Pise i `image_diff_results.json` (dva snimka se ponavljaju radi razlike izmedju pokretanja). Isecci i par `shadow_map`/`shadow_rt` su iz native rendera (velicina prozora: na pinovanom endzinu headless snimanje daje 1280x720, ne forsiranih 1920x1080), ostalo je 1024x576. Taj par se snima nad privremenom kopijom scene sa samo dve ukljucene baklje, jer mapa senki drzi najvise dve tackaste svetlosti |
| `gen_teaser_print.py` | ne | `figures/teaser_print.png` i `teaser_raster_print.png`: Slika 1.1 srpskog izdanja, iste dve slike isecene i jednako posvetljene radi crno-bele stampe. `thesis_shots.py` ga poziva posle snimanja |
| `gen_flip_compare.py` | ne | `latex-sr/figures/flip_cmp_*.png` i `latex-sr/data/flip-compare-macros.tex`: slika poređenja sa referencom i mape greške FLIP, iz `latex/figures/` (`--check`; treba `flip_evaluator`) |
| `check_page_fill.py` | ne | nista: cita izgradjeni `main.pdf` i pada ako je neka strana od prve glave nadalje popunjena manje od trecine, osim poslednje strane glave ili priloga; pada i ako naslov apstrakta i njegove kljucne reci (svi njihovi redovi) nisu na istoj strani, za oba apstrakta (engleski i srpski) u svakom izdanju (`--sr` bira srpsko; koristi `pdfinfo`, `pdftoppm` i `pdftotext`, a ako neki fali, Ghostscript `gs`; bez oba pada). `check_thesis.py` ga poziva posle izgradnje, a CI posao `thesis-pdf` za oba izdanja |
| `test_sr_print_figures.py` | ne | nista: proverava da isecci za stampu kadriraju isti sadrzaj i na manjem snimku, bez crnih ivica |
| `check_shot_crops.py` | ne | nista: prolazi kroz `thesis_shots.py` nad sintetickim kadrom i pada ako je neka slika prazna ili pogresne velicine |
| `image_diffs.py` | ne | brojevi razlika slika iz teksta engleskog izdanja (glave 3 i 4); `thesis_shots.py` ga poziva posle snimanja. Pokrenut sam ispisuje ono sto se dobija iz committovanih slika |
| `raycount_denoise_sweep.py` | da | `raycount_denoise_results.json` plus slike `spp_sweep_*.png` i `denoise_compare_*.png` |
| `halfres_sweep.py` | da | `halfres_results.json`: GI i AO u pola naspram pune rezolucije (kvalitet i cena), ulaz za `gen_quality_tables.py` |
| `exposure_check.py` | da | `exposure_results.json`: dobit kvaliteta samo nad osvetljenim pikselima (maska po referenci), ulaz za `gen_quality_tables.py` |
| `effect_separation.py` | ne | nista: iz perf baseline-a ispisuje koje se razlike cene po efektu izdvajaju iz rasipanja |
| `gen_sr_print_figures.py` | ne | varijante za štampu u `latex-sr/figures/` (posvetljeni ili invertovani renderi iz `latex/figures/`) |
| `gen_en_print_figures.py` | ne | `latex/figures/print_*.png`: varijante za stampu engleskog izdanja (posvetljeni ili iseceni renderi; zajednicke sa srpskim kopira iz `latex-sr/figures/`; parove refleksija, SSR/RT i konus, koje oba izdanja citaju odavde, isece sa gamom po slici). Pokrenuti posle `sr_print_figures.py` i `gen_sr_print_figures.py` |
| `gen_motion_shadow_figure.py <run>/png` | ne | `latex/figures/motion_shadow_*.png` (oba izdanja): senka kocke u referenci, sa senkama inline i sa stohastickim, iz sacuvanih kadrova merenja u kretanju (RX 9060 XT, 29.12.2026). Kadrovi nisu u repou; skripta prima samo te fajlove (SHA-256) |
| `gen_omm_figure.py` | ne | `figures/omm_classify.png` u `latex/` i `latex-sr/` (isti pikseli geometrije; srpska varijanta je za štampu: tamno = neprozirno i u teksturi i u mikrotrouglovima, nepoznati šrafirani, legenda iz `sr_terms.py`) i `latex/data/omm-macros.tex`, iz Sponza mreze i teksture u submodule-u. Bajt-identican PNG daje matplotlib 3.10.8 |
| `sr_print_figures.py` | ne | `latex-sr/figures/print_*.png`: uvecani i posvetljeni isecci za crno-belu stampu (i ivica tvrde/meke senke) i mape razlike AO i refleksija, iz slika u `latex/figures/`. Pokrenuti posle svakog novog snimanja |
| `gen_perf_tables.py` | ne | `data/perf-{effects,passes,shadow-strategy,macros}.tex` iz `Scripts/perf-baseline/` |
| `gen_perf_plots.py` | ne | `data/{ladder,passcost-vendor,quality-spread,shadow-strategy,shadow-cards,flip-rank,tradeoff,tradeoff-seg}.dat` za pgfplots, `data/perf-tradeoff.tex` |
| `gen_quality_tables.py` | ne | `data/{quality,raycount,denoise-eval,motion,motion-probes}.tex` i `quality-macros.tex`; tabele kretanja iz osnovnih vrednosti endzina ili iz skupa `motion_run.py` (vidi "Tabele kretanja iz skupa") |
| `gen_ddgi_tables.py [--run DIR] [--check]` | ne | `data/ddgi-{macros,cost,quality}.tex` oba izdanja iz `gpu-runs/ddgi-<commit>/` (izlaz `ddgi_run.py`): razlika u ms sa rasponom po parovima, FLIP/PSNR/SSIM bez i sa probama, rasipanje ponovljenog snimanja, kartica i commit; fajl ili polje koje fali je greska. `check_thesis.py` ga ne pokrece |
| `gen_shader_tables.py` | ne | `data/shader-occupancy.tex`, `data/rga-macros.tex` i `data/occupancy-{curve,marks}.dat` iz RGA baseline-a |

Generatori tabela i `gen_perf_plots.py` uz `latex/data/` pisu i `latex-sr/data/`: iste brojeve sa
srpskim zaglavljima i nazivima redova (`sr_terms.py`; termin bez prevoda je greska). Tamo idu samo
fajlovi koji se od engleskih razlikuju. Srpski `.tex` izlaz ima decimalni zarez
(`{,}`); `.dat` fajlovi zadrzavaju tacku jer ih parsira pgfplots, a zarez na osama postavlja preambula
`latex-sr/main.tex`.

Generatori tabela i `gen_flip_compare.py` imaju `--check` (pokriva oba izdanja), koji ne pise nista i vraca ne-nulti kod ako je izlaz zastareo u
odnosu na baseline. To je kapija: ako `--check` prijavi STALE, brojevi u tezi vise ne odgovaraju
merenjima.

```
py check_shot_crops.py   # svi alati: Python 3.8+, gen_shader_tables.py trazi 3.10+
py thesis_shots.py
py raycount_denoise_sweep.py
for g in gen_perf_tables gen_perf_plots gen_quality_tables gen_shader_tables; do py $g.py --check; done
```

### Alati za analizu teksta

Ne proizvode nista u tezi; sluze za odrzavanje. Gde nema `--sr`, alat radi samo nad `latex/`.

| Skripta | Cemu sluzi |
|---|---|
| `check_thesis.py` | Sve mehanicke provere oba izdanja odjednom (`--fast` preskace pdflatex). Za `gen_*` provere treba submodul `master-rad/Snowstorm-Engine`; CI posao `thesis-pdf` je pokrece sa `--fast`. I sa `--fast` pokrece svaki `test_*.py` ovog foldera: pad bilo kog je `FAIL`, a fajl kome fali paket (`numpy`, `PIL`, `flip_evaluator`, `matplotlib`) ispisuje se po imenu kao `SKIP`. |
| `check_refs.py [--sr] [--refs-only]` | `\ref`, `\eqref` i `\pageref` bez `\label` (ili `label=` listinga) u istom izdanju: `main.tex` i fajlovi koje on uvlači. Uz to citati i labele izgubljeni u odnosu na git `HEAD` i necitirane stavke literature. `--refs-only` radi samo prvu proveru; `check_thesis.py` je tako pokreće za oba izdanja. |
| `check_float_refs.py [--sr]` | Slike i tabele na koje nijedan `\ref` ne upucuje. |
| `check_abbrev_order.py [--sr] [--fix]` | Azbucni red spiska skracenica; `--fix` ga presloži. |
| `scan_control_chars.py [--sr]` | Zalutali kontrolni znakovi u LaTeX izvoru koje build ne prijavljuje. |
| `scan_semicolons.py` | Broj tacka-zareza u prozi; `check_thesis.py` ga ispisuje kao savet, ne kao kapiju. |
| `scan_ai_tells.py` | Ucestalost ustaljenih fraza i duzine recenica; meri stil, ne sluzi za prikrivanje AI doprinosa. |
| `draft_build.py` | PDF sa smanjenim slikama za slanje postom (`latex/Vuk-Djordjevic-2024-3102-master-rad.pdf`, gitignore). |
| `review_build.py` | PDF sa numerisanim redovima za komentare (`latex/main-review.pdf`, gitignore). |
| `page_sheets.py` | Strane izgradjenog `latex/main.pdf` po vise na listu, za vizuelni pregled preloma (`latex/_sheets/`). |
| `trim_inventory.py` | Snima skup citata, generisanih makroa, izmerenih decimala i labela pre skracivanja i uporedjuje posle (`snapshot` / `compare`). Skracivanje sme da brise recenice, ne sme da izgubi merenje ili citat; ovim se to proverava umesto da se tvrdi. Brojeve broji samo u prozi, jer su decimale unutar TikZ koordinata i sirina slika raspored, ne merenje. |
| `section_sizes.py` | Broj reci po `\section`, da skracivanje gadja najvece blokove umesto da svuda pomalo struze. Broji i sadrzaj plutajucih okruzenja, pa je sekcija sa dosta slika naduvana u odnosu na svoju prozu. |
| `find_dupes.py` | Parovi recenica koje tvrde isto na dva mesta, rangirani po deljenim retkim recima. Brisanje druge tvrdnje ne gubi informaciju, za razliku od brisanja jedinstvenog pasusa. |

`.capture-cache/` je medjukorak (`.npy` readback po snimku) i gitignore-ovan je.

### Poredjenja koja traze GPU

| Skripta | GPU | Sta proizvodi |
|---|---|---|
| `reflection_denoise_ab.py` | da | `reflection_denoise_results.json`: FLIP, PSNR, SSIM i tFLIP refleksija sa a-trous filterom (3 iteracije) i bez njega (0), na ruti `Sponza-Motion`; krak 0 se snima dvaput (`repeatOfFirstArm`), da se rasipanje dva snimanja u pokretu odvoji od razlike prema `quality-motion` (RG2 #126) |
| `repeatability_floors.py` | da | `repeatability_results.json`: pragovi ponovljivosti za `tab:metrics`, najveca razlika dva snimanja iste konfiguracije |
| `test_gpu_ab.py` | ne | nista: proverava gornje dve skripte nad sintetickim snimcima i pada na gresku |
| `test_motion_set.py` | ne | nista: proverava `gen_quality_tables.py --motion-set` nad skupom koji `motion_run.py` upise sa laznim Runtime procesom |
| `test_check_refs.py` | ne | nista: proverava `check_refs.py` nad malim privremenim izdanjima (referenca na labelu koja postoji samo u drugom izdanju mora da padne) |
| `test_check_thesis.py` | ne | nista: proverava da kapija `check_thesis.py` za ostatke merge konflikta imenuje fajl i red svakog markera u oba izdanja, i da prolazi na `.tex` fajlovima iz repozitorijuma |
| `test_check_page_fill.py` | ne | nista: proverava da `check_page_fill.py` bez popplera cita imenovana odredista i brojeve strana iz malog PDF-a |
| `test_motion_run.py` | ne | nista: proverava `motion_run.py` i `motion_jod.py` nad skriptama endzina sa laznim Runtime procesom |
| `test_gen_ddgi_tables.py` | ne | nista: proverava `gen_ddgi_tables.py` nad rezultatima koje `ddgi_run.py` upise sa zamenama za skripte endzina |
| `test_ddgi_run.py` | ne | nista: proverava `ddgi_run.py` sa zamenama za `perf-bench.py` i `quality-bench.py` |
| `test_specocc_run.py` | ne | nista: proverava `specocc_run.py` sa zamenama za `perf-bench.py` i `quality-bench.py` |

## Tabele kretanja iz skupa

Posle `motion_jod.py <skup>`, iz `master-rad/teza/tools`:

```
python gen_quality_tables.py --motion-set ../gpu-runs/<skup>              # pise tabele i makroe, ispisuje poredjenje
python gen_quality_tables.py --motion-set ../gpu-runs/<skup> --check      # samo ispis, nista ne pise
python gen_quality_tables.py --motion-set ../gpu-runs/<skup> --omit-jod   # skup bez JOD: bez kolone i JOD makroa
```

`--motion-set` vazi za jedan poziv. Da bi `--check` (i CI) posle commit-a novih brojeva ostao zelen, skup se
commit-uje u `teza/gpu-runs/<skup>/` (`manifest.json` i `run*/` bez `png/`, koji git ionako preskace), a
`tools/motion_set.txt` ga imenuje jednim redom: `gpu-runs/<skup>`, uz ` omit-jod` ako JOD nema.

Odbija se skup bez `"complete": true`, sa tehnikom ili ocenom koja fali i, bez `--omit-jod`, bez JOD.
Stampa se `run1` (jedno stvarno merenje, sa svojim ocenama po tacki), a `run2` sluzi samo za prag: najveca
`|run1 - run2|` po meri preko tehnika (`\mFloorFlip`, `\mFloorTflip`, `\mFloorLag`, `\mFloorJod`,
`\mFloorPsnr`, `\mFloorSsim`; za pojedinacnu tacku rute `\mFloorProbe{Flip,Tflip,Lag,Jod}`). Kartica i commit
endzina su `\mAdapter` i `\mEngine`. Ispis daje staro, novo i prag po tehnici, poredak, parove unutar praga,
parove kojima se poredak obrnuo i par sa a-trous filterom refleksija (RG2 #126), koji ne ulazi ni u jednu
generisanu tabelu.

## Brojevi koji ne dolaze odavde

Tabele cene po efektu, vremena po prolazu i zauzetosti registara citaju se iz committovanih baseline-a
u endzinu, ne iz ovih skripti:

```
cd ../../Snowstorm-Engine
py Scripts/perf-bench.py --gpu 9070      # verifikuje da baseline-i i dalje vaze
py Scripts/rga-occupancy.py --spv-dir Engine/cache/shaders-cook
```

Baseline-i su kljucirani po adapteru (`Scripts/perf-baseline/<uredjaj>/`), pa brojevi za 9070 XT i
5070 dolaze iz iste generacije merenja pri istoj rezoluciji i fiksiranoj pozi kamere.

### Razlike slika u tekstu

"Nivoi od 255" su srednja apsolutna razlika RGB kanala dva 8-bitna snimka. Ova definicija iz
committovanih slika daje ukucane 6.2, 11.8, 43.7 i 35.4, a iz slika ranijih commit-a 3.3 (`0051466`)
i 8.8 (`ce7d56c`).

Ove brojeve nijedna skripta ne racuna, jer se njihova definicija ne da rekonstruisati iz teksta,
istorije i koda:

| Broj | Gde | Sta nedostaje |
|---|---|---|
| 0.16 | ch3, `cone_scale` | sest poza kamere |
| 9.0% naspram 0.0% skoro belih piksela | ch4 `fig:ssvsrt-refl` | prag za "skoro belo" (srednja vrednost kanala >= 200 daje 9.4%) |
| 36 piksela polusenke | ch3 `sec:senke` | postupak merenja sirine |
| parovi FLIP/PSNR/SSIM u tekstu glave 4 | ch4 | konfiguracije endzina |

Spisak pokriva brojeve razlika slika koji su provereni, ne sve ukucane brojeve u tezi.

## Poza kamere

`rot` je `[pitch, yaw, roll]` u radijanima i **pozitivan pitch gleda NAGORE**
(`TransformComponent` gradi Y*X*Z nad -Z napred). Imena poza u `thesis_shots.py` opisuju sta se
zaista vidi, ne znak ugla.
