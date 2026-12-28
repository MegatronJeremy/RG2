# Glossary (EN → SR)

Consistent Serbian terminology for the translation pass. `keep` means the English term is the
standard in Serbian CS writing and should stay in English (optionally glossed on first use).
Fill/adjust as we translate; this is the single source of truth for terms.

| English | Serbian (preferred) | Note |
|---|---|---|
| ray tracing | praćenje zraka / ray tracing (`keep`) | `praćenje zraka` kao u naslovu rada |
| rasterization | rasterizacija | |
| hybrid rendering | hibridno renderovanje | |
| inline ray tracing / ray query | upit zraka (eng. ray query) | `VK_KHR_ray_query` |
| ray tracing pipeline | ray tracing pipeline (`keep`) | vs ray query |
| shader binding table (SBT) | SBT (`keep`) | |
| acceleration structure | struktura ubrzanja | akceleraciona struktura also ok |
| bounding volume hierarchy (BVH) | BVH (`keep`) | hijerarhija graničnih zapremina |
| TLAS / BLAS | TLAS / BLAS (`keep`) | top/bottom-level accel structure |
| global illumination (GI) | globalno osvetljenje | |
| ambient occlusion (AO) | ambijentalna okluzija | |
| instance (TLAS) | primerak | (eng. instances) pri prvom pominjanju, u 2.2 |
| reflections | refleksije | |
| shadows | senke | |
| soft shadows | meke senke | |
| denoising | uklanjanje šuma (eng. denoising); denoiser: filtar za uklanjanje šuma | |
| SVGF | SVGF (`keep`) | spatiotemporal variance-guided filtering |
| à-trous wavelet filter | à-trous filter | |
| temporal accumulation | temporalna akumulacija | |
| temporal anti-aliasing (TAA) | TAA (`keep`) | |
| reprojection | reprojekcija | |
| disocclusion | disokluzija | |
| G-buffer | G-bafer | |
| forward rendering | forward (direktno) renderovanje | |
| depth prepass / early-Z | depth prepass / rani-Z | |
| motion vectors | vektori kretanja | |
| jitter | džiter / pomeraj poduzorka | |
| engine | mašina za iscrtavanje (eng. rendering engine) | ne `engine` |
| pipeline | protočna obrada (eng. pipeline) | |
| render graph | graf renderovanja | |
| render pass | prolaz (renderovanja) | |
| compute shader | program za računanje (eng. compute shader) | oblik iz gl. 2 |
| samples per pixel (spp) | uzoraka po pikselu | |
| frame time | vreme slike (eng. frame time) | |
| variance | varijansa | |
| irradiance / radiance | iradijansa / radijansa | |
| path tracing | praćenje putanja (eng. path tracing) | referentni postupak |
| ground truth | referentni izlaz / ground truth (`keep`) | |
| PSNR / SSIM / LPIPS | PSNR / SSIM / LPIPS (`keep`) | metrike kvaliteta |
| screen-space | screen-space (`keep`) | u prostoru ekrana |
| probe / irradiance probe | proba iradijanse | DDGI |
| reservoir sampling | reservoir sampling (`keep`) | ReSTIR |
| occupancy | zauzetost (occupancy) | RGA/GPU |
| entity-component-system (ECS) | ECS (`keep`) | |
| ladder / rung | lestvica / prečka | konfiguracije koje dodaju po jedan efekat (ch.4) |
| lag | kašnjenje | quality-motion |
| frame | slika | ne `frejm`, ne `kadar` |
| shading / shader | senčenje / program za senčenje (eng. shader) | ne `šejder` |
| mesh | mreža | |
| baseline | bazna linija | |
| gate (benchmark) | kapija | |
| vendor | proizvođač | u složenicama `međuvendorski`, `cross-vendor` |
| penumbra | penumbra | ne `polusenka` |

Srpski oblik sa engleskim u zagradi pri prvom pominjanju, dalje samo srpski. Uvod i sažetak ga već koriste.
