# GPU run t3: AMD Radeon RX 9060 XT, 2026-12-28 (potpun)

Engine `638503a3`, RG2 `a044f98`, Debug bez prozora, 1920x1080; vremena ne sadrže prikaz na ekran. Drajver i ostali podaci: [`manifest.json`](manifest.json).

Skup za sebe: ne menja osnovne vrednosti ni slike RX 9070 XT i RTX 5070, i nijedan generator ga ne čita.

| Folder | Sadržaj |
|---|---|
| `engine/` | osnovne vrednosti za kvalitet, kretanje i vreme |
| `tools/` | JSON izlazi mernih skripti |
| `logs/` | logovi svih koraka |

Slike run-a nisu u repozitorijumu (manifest čuva njihove otiske); u `latex/figures/` su samo one koje poglavlje koristi, iz run-a t2.

## Poređenje sa t2 (ista kartica i revizija)

Najveća razlika po meri, preko konfiguracija iz osnovnih vrednosti:

| Meri se | FLIP | PSNR (dB) | SSIM | tFLIP | kašnjenje |
|---|---|---|---|---|---|
| mirna slika (33 slike) | 0,0004 | 0,015 | 0,0003 | | |
| kretanje (11 postupaka) | 0,021 | 0,81 | 0,014 | 0,020 | 0,031 |

Vreme slike: do 0,033 ms. `cvvdpJod` je prazan (ColorVideoVDP nije instaliran).

## Mere kretanja (RG2 #126)

- `reflection_denoise_ab` snima krak bez filtra dvaput zaredom: oba snimanja daju iste ocene na sve cifre (FLIP 0,1776, PSNR 20,75).
- `quality-motion` za istu konfiguraciju `all-rt`, 17 minuta ranije u istom run-u, daje FLIP 0,2003 i PSNR 19,20.
- Mogući uzrok (po kodu revizije `638503a3`): šum i podrhtavanje kamere (jitter) zavise od rednog broja slike programa, a ruta počinje kad se scena učita. Isti kadar rute zato može da dobije drugačiji šum u drugom pokretanju. Snimanja kretanja taj redni broj ne beleže, pa uzrok nije potvrđen.
- `captured at frame … (fixed window)` u `logs/motion-*.log` potiče od mirnih kontrolnih snimaka, a `(converged)` u `motion-raster.log` od referenci (sve su to zasebni procesi); snimanja kretanja takvu liniju ne ispisuju. Po kontrolnim snimcima se učitavanje u jednom procesu završi oko 20. slike, a u drugom tek oko 480.
- Zato se vrednosti A/B porede samo međusobno.
