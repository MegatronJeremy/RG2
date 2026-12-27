# GPU run t2: AMD Radeon RX 9060 XT, 2026-12-27 (nepotpun)

Engine `638503a3`, RG2 `4aa433d`, Debug bez prozora, 1920x1080; vremena ne sadrže prikaz na ekran. Drajver i ostali podaci: [`manifest.json`](manifest.json).

Skup za sebe: ne menja osnovne vrednosti ni slike RX 9070 XT i RTX 5070, i nijedan generator ga ne čita.

| Folder | Sadržaj |
|---|---|
| `engine/` | osnovne vrednosti za kvalitet, kretanje i vreme |
| `tools/` | JSON izlazi mernih skripti |

Od logova je priložen samo `reflection_denoise_ab.log`; ostale navedene u manifestu ovde nema.

Slike run-a nisu u repozitorijumu; u `latex/figures/` su samo one koje poglavlje koristi (`ssvsrt_ssr`, `ssvsrt_rtrefl`).

## Ograde

- `reflection_denoise_ab` je pao: rezultat je imao prazna polja `flipHdr` (ispravljeno u `tools/reflection_denoise_ab.py`), pa njegov JSON nije sačuvan. Log: bez filtra / sa 3 iteracije FLIP 0,2040 / 0,2042, PSNR 18,88 / 18,88, SSIM 0,6757 / 0,6735.
- Te ocene ne idu u tezu: merenje kretanja iz istog run-a za `all-rt` sa podrazumevanim 0 iteracija daje FLIP 0,1878, PSNR 19,36 i SSIM 0,6782. Razlika je neobjašnjena.
- ColorVideoVDP nije bio instaliran (`cvvdpJod` je prazan).
