# GPU run t5: AMD Radeon RX 9060 XT, 2026-12-29 (potpun)

Engine `638503a3`, RG2 `9593738`, Debug bez prozora, 1920x1080; vremena ne sadrže prikaz na ekran. Drajver i ostali podaci: [`manifest.json`](manifest.json).

Skup za sebe: ne menja osnovne vrednosti RX 9070 XT i RTX 5070, i nijedan generator ga ne čita.

| Folder | Sadržaj |
|---|---|
| `engine/` | osnovne vrednosti za kvalitet, kretanje i vreme |
| `tools/` | JSON izlazi mernih skripti |
| `logs/` | logovi svih koraka |

Od slika su u `latex/figures/` samo `shadow_map.png` i `shadow_rt.png` (dve uključene baklje, 1280x720); ostale nisu u repozitorijumu (manifest čuva njihove otiske).

## Poređenje sa t3 (ista kartica i revizija)

Najveća razlika po meri:

| Meri se | FLIP | PSNR (dB) | SSIM | tFLIP | kašnjenje |
|---|---|---|---|---|---|
| mirna slika (33 slike) | 0,0001 | 0,009 | 0,0004 | | |
| kretanje (11 postupaka) | 0,098 | 4,40 | 0,052 | 0,015 | 0,114 |

Vreme slike: do 0,037 ms.

Razlike kretanja su po pojedinačnoj slici rute, odnosno po paru susednih slika.

**Mere kretanja ovog skupa ne koristiti:** `638503a3` snima sliku N rute kao N+1 (Snowstorm-Engine #642). Brojevi u tezi su iz skupa `m4` (`815d6ea9`). `cvvdpJod` je prazan (ColorVideoVDP nije instaliran).
