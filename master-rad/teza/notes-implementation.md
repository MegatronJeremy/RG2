# Implementation notes: engine `b253f916`

Facts that are easy to get wrong, read in Snowstorm Engine `b253f916` (the revision the times were
measured on). The description of the implementation is in
[04-realizacija.tex](latex-sr/chapters/04-realizacija.tex). The pinned submodule is newer:
`git show b253f916:<path>` reads the measured source.

## Rays

| Effect | Rays (default) | Resolution | Source |
|---|---|---|---|
| Soft shadows, inline (default technique) | `SHADOW_RAY_COUNT` = 2 **per light** | full | `Engine/Shaders/DefaultLit.frag.hlsl` |
| Stochastic shadows (off by default) | `render.shadows.rays` = 4 **per pixel**, one picked light each | `render.shadows.scale` = 1.0 | `Engine/Shaders/Shadow.comp.hlsl` |
| AO | `render.ao.rays` = 2 | `render.ao.scale` = 0.5 | `Engine/Shaders/AO.comp.hlsl` |
| Reflections | `render.reflections.rays` = 1 | full | `Engine/Shaders/Reflection.comp.hlsl` |
| GI | `render.gi.rays` = 2 | `render.gi.scale` = 0.5 | `Engine/Shaders/GI.comp.hlsl` |

- Shadow and AO rays stop at the first hit; reflections and GI take the closest one.
- A hard shadow is one ray per light.
- Effect modes are `render.{shadows,ao,reflections,gi}.mode`. Shadows default to 1 (shadow map), the
  other three to 0 (off); 2 is ray traced.
- `Sponza.world` holds 10 lights, of which the thesis measurements have 5 enabled.

## Acceleration structures (`Snowstorm-Core/Source/Platform/Vulkan/`)

- TLAS: full build (no refit) after `vkDeviceWaitIdle`, only when the scene is dirty
  (`TlasBuildSystem`).
- BLAS: per mesh, cached, `PREFER_FAST_TRACE`.

## Denoiser

- The reflection a-trous is off (`render.reflections.denoise.iterations` = 0); GI and AO run 3
  iterations.
- The hit-distance edge stop defaults to 0 for AO and reflections.

## Measurement

- Inline shadows are traced in the forward pass, so their cost is a forward-pass delta. GI, AO and
  reflections have passes of their own (`Snowstorm-Core/Source/Snowstorm/Render/ViewportEffects.cpp`).
- The in-engine compare mode (`render.compare`, `render.metrics`) draws its reference with raster
  shadows (`forceRasterShadow`), so it cannot score ray-traced shadows.
