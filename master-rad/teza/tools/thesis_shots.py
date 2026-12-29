#!/usr/bin/env python3
"""Captures the rendered figures of the thesis into latex/figures/ (all but those of
raycount_denoise_sweep.py and gen_omm_figure.py) and writes the image-difference numbers the prose
quotes (image_diffs.py) to image_diff_results.json. Reuses the engine's
quality-bench.py run_capture/camera_env (headless Snowstorm-Runtime.exe, env-var CVar overrides,
.npy readback), so a figure is reproduced by the same path the quality gate measures.

Lives in the thesis rather than in the engine because which shots the thesis needs is thesis
knowledge: the engine submodule is standalone and must not reach up into its parent.
"""
import atexit
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

import gen_teaser_print
import image_diffs

THESIS_DIR = Path(__file__).resolve().parents[1]           # master-rad/teza
REPO_ROOT = THESIS_DIR.parent / "Snowstorm-Engine"          # the engine submodule

_spec = importlib.util.spec_from_file_location("quality_bench", REPO_ROOT / "Scripts" / "quality-bench.py")
_qb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_qb)
run_capture, camera_env = _qb.run_capture, _qb.camera_env

# quality-motion owns the route, its probe frames and the route-frame capture, so the one shot that
# has to fly borrows them rather than restating the route file here and letting the two drift.
_mspec = importlib.util.spec_from_file_location("quality_motion", REPO_ROOT / "Scripts" / "quality-motion.py")
_qm = importlib.util.module_from_spec(_mspec)
_mspec.loader.exec_module(_qm)

FIG_DIR = THESIS_DIR / "latex" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

BUILD_DIR = REPO_ROOT / "build"
LAYER_PATH = REPO_ROOT / "vcpkg" / "installed" / "x64-windows" / "bin"
EXE = BUILD_DIR / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
SCENE = "Projects/Sandbox/assets/scenes/Sponza.world"

# rot is [pitch, yaw, roll] in radians. POSITIVE PITCH LOOKS UP: TransformComponent builds Y*X*Z
# against a -Z forward, giving forward.y = sin(pitch). The names below say what is actually framed.
ATRIUM = {"pos": [8.519126892089844, 1.4949023723602295, -0.4308139383792877], "rot": [0.027, 1.496, 0.0]}
CEILING = {"pos": [8.519126892089844, 1.4949023723602295, -0.4308139383792877], "rot": [0.55, 1.496, 0.0]}
FLOOR = {"pos": [8.519126892089844, 1.4949023723602295, -0.4308139383792877], "rot": [-0.5, 1.496, 0.0]}
# The sunlit floor strip's transverse edge is the one shadow boundary in the scene with a long
# occluder-to-receiver throw (the roof light-well lip, ~10.4 units up), so it is what the soft-shadow
# pair frames. It is shot from NAVE_URNS below rather than from a pose of its own: the same edge is
# in view there and it fills more of the frame.
# Shallow pitch: the arcade recedes across most of the frame, which maximises the grazing-angle
# specular where RT reflections differ most from the prefiltered-environment fallback.
GRAZING = {"pos": [8.519126892089844, 1.4949023723602295, -0.4308139383792877], "rot": [0.22, 1.496, 0.0]}
# Further down the nave and lower, so two urns stand ON the sunlit floor rather than beside it. Chosen
# by measuring six candidate poses for the share of pixels differing strongly between
# render.shadows.mode 1 and 2: this doubles it (4.2% over 30/255 against the sunlit strip's 2.3%,
# measured with all four torches on), and the extra difference sits on the urn bases rather than on a
# global brightness shift. The difference that reads in print is the long shadow edge on the floor
# (sharp with the map, soft when traced), not a detached or smeared contact shadow at the urns, so the
# caption of fig:shadow-vs-map claims only that.
NAVE_URNS = {"pos": [4.0, 1.30, -0.4308139383792877], "rot": [-0.32, 1.496, 0.0]}

BASE_ENV = {"SS_RENDER_AA": "2"}
ALL_RT = {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2", "SS_RENDER_AO_MODE": "2",
          "SS_RENDER_REFLECTIONS_MODE": "2", "SS_RENDER_GI_MODE": "2"}
TECH_FRAMES = 90
TECH_MAXFRAMES = 200
REF_FRAMES = 400

# name, viewpoint, env overrides, is_reference
SHOTS = [
    ("teaser", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2", "SS_RENDER_AO_MODE": "2",
                        "SS_RENDER_REFLECTIONS_MODE": "2", "SS_RENDER_GI_MODE": "2"}, False),
    # Same pose and exposure as the teaser with every ray-traced effect off, so Figure 1.1 can put the
    # two side by side. Shadows stay on the raster path (mode 1) rather than off: the comparison is
    # rasterization as it is actually shipped, not a strawman with no shadows at all.
    ("teaser_raster", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "1", "SS_RENDER_AO_MODE": "0",
                               "SS_RENDER_REFLECTIONS_MODE": "0", "SS_RENDER_GI_MODE": "0"}, False),
    # Penumbra width is 2*H*tan(theta/2) in the source's angular size theta, so it needs a receiver with
    # a distant occluder H. The sun is the only light in Sponza that has one: the other four enabled
    # lights are torches a couple of units from the walls they light. Hence the sunlit floor strip, whose
    # transverse edge is cast by the roof light-well lip ~10.4 units up.
    #
    # render.shadow.source_radius stays at its 0.1 default. Widening it does move the frame a lot, but
    # most of that is not penumbra: DefaultLit.frag.hlsl:179-185 skips cone samples below the shading
    # normal's horizon while :207 still divides by the full SHADOW_RAY_COUNT, so a wider cone
    # systematically darkens grazing surfaces. At a 1.5-unit radius that wash is 75% of the total
    # difference (signed mean -1.20: soft darker on 22% of pixels against lighter on 8%). Driving the sun
    # keeps the sign right (+1.46, lighter on 7.5% against darker on 5.2%) since the near-vertical sun
    # meets the floor at dot(N,dir) ~ 1, where nothing is horizon-rejected.
    #
    # 3 degrees is ~6x the sun's real 0.53 and is a deliberate didactic exaggeration: at the physical
    # angle the penumbra on this edge is ~36 px of a 2560-wide capture, invisible once scaled into the
    # page. The caption states the value.
    #
    # render.shadows.rays is not set: SHADOW_RAY_COUNT is a compile-time #define
    # (DefaultLit.frag.hlsl:152), and the CVar feeds only the stochastic pass (ViewportEffects.cpp:982),
    # which render.shadows.stochastic leaves off by default, so mode 2 runs the inline path and ignores it.
    # Framed from NAVE_URNS rather than from further back. Same shadow edge, same physics, closer camera:
    # measured over four candidate poses, the soft-versus-hard difference covers 7.0% of the frame here
    # against 4.6%, and the median penumbra band is 97 px against 50. That is camera proximity rather
    # than a wider penumbra in world space, which is exactly the problem worth fixing, since the effect
    # is already at the edge of what survives being scaled into the page. The urns also give the reader
    # something of known size beside the gradient.
    #
    # What this pair CANNOT show is the penumbra widening with occluder distance, which is the property
    # that really separates an area light from a point one. The sun here sits 80 degrees above the
    # horizon (Direction normalises to (-0.16, -0.985, 0.06)), so a shadow runs 0.18x the occluder's
    # height and there is no length over which to widen. Showing it would mean tilting the sun on top of
    # the angle exaggeration below, and two stacked distortions to demonstrate one property is a worse
    # trade than leaving that property to the cone diagram, which states it as geometry instead.
    ("shadow_hard", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2",
                                "SS_RENDER_SHADOW_SUN_ANGLE_DEG": "3.0", "SS_RENDER_SHADOW_SOFT": "0"}, False),
    ("shadow_soft", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2",
                                "SS_RENDER_SHADOW_SUN_ANGLE_DEG": "3.0", "SS_RENDER_SHADOW_SOFT": "1"}, False),
    # The cone A/B is invisible in a COMPOSITED frame (cone_scale 0 vs 3 moves 0.16/255 at the best of
    # six poses tried) because the reflection is a small additive term next to direct lighting. In the
    # raw reflection buffer it is the dominant signal: the same A/B moves 43.7/255 and drops
    # high-frequency energy from 16.4 to 8.8. Same lesson as the effect gallery: isolate the signal.
    ("cone_sharp", GRAZING, {**BASE_ENV, "SS_RENDER_REFLECTIONS_MODE": "2", "SS_RENDER_DEBUGVIEW": "3",
                             "SS_RENDER_REFLECTIONS_MAX_ROUGHNESS": "1.0",
                             "SS_RENDER_REFLECTIONS_CONE_SCALE": "0"}, False),
    ("cone_glossy", GRAZING, {**BASE_ENV, "SS_RENDER_REFLECTIONS_MODE": "2", "SS_RENDER_DEBUGVIEW": "3",
                              "SS_RENDER_REFLECTIONS_MAX_ROUGHNESS": "1.0",
                              "SS_RENDER_REFLECTIONS_CONE_SCALE": "3"}, False),
    # These four isolate ONE effect, so everything else should be the configuration the thesis
    # recommends rather than whatever the defaults happen to be. Shadows are traced here: the raster
    # path caps at MAX_SHADOW_POINTS = 2 while Sponza has four enabled shadow-casting point lights, so
    # leaving it at the default renders two torches with no shadow at all and puts an artifact in a
    # figure whose subject is something else entirely.
    ("refl_off", GRAZING, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2"}, False),
    ("refl_rt", GRAZING, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2",
                          "SS_RENDER_REFLECTIONS_MODE": "2",
                          "SS_RENDER_REFLECTIONS_MAX_ROUGHNESS": "1.0"}, False),
    # AO on its own, composited, cropped by urn_crop below. Shadows are traced for the same reason
    # the reflection pair traces them: the raster cap would leave two torches unshadowed and put an
    # artifact in a figure whose subject is something else.
    ("ao_off", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2"}, False),
    ("ao_on", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2",
                          "SS_RENDER_AO_MODE": "2"}, False),
    ("gi_off", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2"}, False),
    ("gi_on", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2",
                       "SS_RENDER_GI_MODE": "2"}, False),
    ("pt_ref", ATRIUM, {"SS_RENDER_PATHTRACE": "1", "SS_RENDER_PATHTRACE_CLAMP": "0",
                        "SS_RENDER_PATHTRACE_WEIGHTCLAMP": "0"}, True),

    # render.debugview writes its overlay through the same LDR chain as the beauty pass, so every mode
    # is capturable headlessly. Modes 6/7 and 8/9 are raw-vs-denoised pairs of the SAME buffer, which
    # is the denoiser's contribution as an image rather than as a table row.
    ("dbg_ao", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "2"}, False),
    ("dbg_refl", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "3"}, False),
    ("dbg_gi", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "4"}, False),
    ("dbg_normals", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "5"}, False),
    # The half- versus full-resolution GI trace, shown on the buffer itself rather than on the
    # composited frame, where the difference is not measurable. Both scales are named explicitly even
    # though gi_halfres duplicates dbg_gi_raw's config today: the pair has to stay a controlled A/B if
    # the default gi.scale ever moves, and reusing dbg_gi_raw would silently relabel whatever the new
    # default is as "half".
    ("gi_halfres", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "6", "SS_RENDER_GI_SCALE": "0.5"}, False),
    ("gi_fullres", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "6", "SS_RENDER_GI_SCALE": "1.0"}, False),

    # Screen-space against ray-traced in the RAW effect buffer rather than the composited frame. The
    # composited pair (ss_all/rt_all) is dominated by direct lighting, so the off-screen error that is
    # the whole point of tracing is a few grey levels there; the debug views isolate the term itself.
    # SSR writes the same full-res ReflectionTarget as the RT path, so debug view 3 shows both.
    # max_roughness stays at its 0.8 default here. Forcing it to 1.0 puts SSR on every surface
    # including ones whose march cannot hit anything, and its miss path falls back to the prefiltered
    # env cube, so the buffer goes near-white: that is the override talking, not the technique.
    ("ssvsrt_ssr", GRAZING, {**BASE_ENV, "SS_RENDER_REFLECTIONS_MODE": "1",
                             "SS_RENDER_DEBUGVIEW": "3"}, False),
    ("ssvsrt_rtrefl", GRAZING, {**BASE_ENV, "SS_RENDER_REFLECTIONS_MODE": "2",
                                "SS_RENDER_DEBUGVIEW": "3"}, False),
    # These two back both a statistic and a figure. The isolated AO term is median 254 (SSAO) and
    # 255 (RT AO) of 255, with only 14.1% and 17.6% of pixels below 240, which is what makes the
    # near-parity FLIP result unsurprising. As captured the pair is near-white and unreadable in print,
    # so fig:ssvsrt-ao shows it through occlusion_view (1-AO at gain 4), while section sec:poredjenje
    # quotes the numbers from the raw capture.
    ("ssvsrt_ssao", ATRIUM, {**BASE_ENV, "SS_RENDER_AO_MODE": "1", "SS_RENDER_DEBUGVIEW": "2"}, False),
    ("ssvsrt_rtao", ATRIUM, {**BASE_ENV, "SS_RENDER_AO_MODE": "2", "SS_RENDER_DEBUGVIEW": "2"}, False),

    # The raster shadow fallback against the traced one, at the same pose. Chapter 3 asserts the
    # difference (full-res exact visibility, cost linear in light count) and never shows it.
    ("shadow_map", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "1"}, False),
    ("shadow_rt", NAVE_URNS, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2"}, False),

    ("dbg_gi_raw", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "6"}, False),
    ("dbg_gi_denoised", ATRIUM, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "7"}, False),
    ("dbg_shadow_raw", ATRIUM, {**ALL_RT, "SS_RENDER_SHADOWS_STOCHASTIC": "1",
                                "SS_RENDER_DEBUGVIEW": "8"}, False),
    ("dbg_shadow_denoised", ATRIUM, {**ALL_RT, "SS_RENDER_SHADOWS_STOCHASTIC": "1",
                                     "SS_RENDER_DEBUGVIEW": "9"}, False),

    # Two COMPLETE configurations at one pose, not one variable held against three. Shadows differ
    # with the rest because screen space has no analogue of a traced shadow: the shadow map is what
    # that family actually ships. Matching quality-bench's own matrix, where all-rt is the only
    # technique that overrides render.shadows.mode, keeps this pair and the all-RT row of the quality
    # table describing the same renderer.
    ("ss_all", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "1", "SS_RENDER_AO_MODE": "1",
                        "SS_RENDER_REFLECTIONS_MODE": "1", "SS_RENDER_GI_MODE": "1"}, False),
    ("rt_all", ATRIUM, {**BASE_ENV, "SS_RENDER_SHADOWS_MODE": "2", "SS_RENDER_AO_MODE": "2",
                        "SS_RENDER_REFLECTIONS_MODE": "2", "SS_RENDER_GI_MODE": "2"}, False),

    # The animated scene the motion section measures on, seen as the teaser is. The original capture was
    # taken by hand; 94% of its pixels are within 2 of 255 of the teaser committed beside it, the rest
    # being the props and their shadows, which is what identifies the pose and settings.
    ("sponza_motion", ATRIUM, ALL_RT, False),
]

# The raster path maps at most two point lights (MAX_SHADOW_POINTS) and draws the rest unshadowed,
# while the traced path shadows all four torches. The extra torchlight tints the raster panel and hides
# the sun's shadow edge, which is what the pair is there to show. Both panels therefore use a copy of
# SCENE with only two casting torches on, so neither depends on which lights the engine picks.
TWO_TORCH_SCENE = "Projects/Sandbox/assets/scenes/thesis-two-torches.world"

# Shots of a scene other than SCENE.
SCENES = {"sponza_motion": _qm.MOTION_SCENE, "shadow_map": TWO_TORCH_SCENE, "shadow_rt": TWO_TORCH_SCENE}


def keep_two_torches(world: dict) -> dict:
    """Turn off, in place, all but the two casting point lights nearest NAVE_URNS."""
    casters = []
    for entity in world["Entities"]:
        components = entity.get("Components", {})
        light = components.get("Snowstorm::PointLightComponent")
        if light and light["Enabled"] and light["CastShadows"]:
            position = components["Snowstorm::TransformComponent"]["Position"]
            casters.append((math.dist(position, NAVE_URNS["pos"]), entity["UUID"], light))
    for _distance, _uuid, light in sorted(casters, key=lambda c: c[:2])[2:]:
        light["Enabled"] = False
    return world

# Second captures of one configuration, for the run-to-run numbers in the prose. Not figures.
REPEATS = ("gi_fullres", "ssvsrt_rtao")

# Shots whose capture must be cut off at a chosen frame rather than allowed to settle. A moving camera
# never converges, so without a cap the run burns to the engine's 3000-frame safety limit and lands on
# an arbitrary pose.
MAXFRAMES_OVERRIDE = {}

# Debug view 1 is identically black under a pinned camera, since nothing moves, so it is the one shot
# that has to fly. It uses quality-motion's route capture rather than the SHOTS loop above, for two
# reasons: capping a normal run at frame N stops at the Nth RENDERED frame, which includes however
# many frames asset streaming took, while `at_path_frames` indexes the ROUTE and so is reproducible;
# and the animated scene puts moving props in shot, whose vectors break from the wall behind them,
# which is the disocclusion the surrounding text is about. Frame 60 is the `dolly` probe, where
# forward motion gives the radial focus-of-expansion pattern. An earlier version flew the legacy
# circular orbit (camera.path with no file), which is deprecated and framed a near wall.
ROUTE_SHOTS = [
    ("dbg_motion", 60, {**ALL_RT, "SS_RENDER_DEBUGVIEW": "1"}),
]


def occlusion_view(img: np.ndarray) -> np.ndarray:
    """Show 1-AO at a gain, instead of AO directly.

    The AO buffer is almost entirely white (median 254 of 255 for SSAO and 255 for RT AO at this
    viewpoint), so printed as-is both panels read as blank paper and the comparison carries nothing.
    Inverting puts the signal on black and the gain expands the narrow range it occupies. Gain 4
    saturates 1.9% of the SSAO panel and 3.3% of the RT one, so the bright end is not where the
    difference between them lives. Both panels get the identical transform, which is what keeps the
    comparison fair; the caption states it, exactly as the motion-vector view states its own x40.
    """
    return np.clip((255.0 - img[..., :3].astype(np.float32)) * 4.0, 0.0, 255.0)


# Post-transforms applied to a shot before it is written. A shot absent here is written as captured.
# Crop windows are given in pixels of a REF_W x REF_H frame and mapped onto whatever frame comes in. The
# camera fixes the vertical field of view (CameraRuntimeUpdateSystem.cpp, glm::perspectiveRH_ZO), so
# content scales with height and stays centred horizontally; scaling x with width would shift the framing
# whenever the aspect ratio differs.
REF_W, REF_H = 2560, 1369


def crop_window(img: np.ndarray, x: int, y: int, w: int, h: int) -> np.ndarray:
    height, width = img.shape[:2]
    s = height / REF_H
    left = round(width / 2 + (x - REF_W / 2) * s)
    top, cw, ch = round(y * s), round(w * s), round(h * s)
    if left < 0 or top < 0 or left + cw > width or top + ch > height:
        raise ValueError(f"crop window ({x}, {y}, {w}, {h}) does not fit a {width}x{height} frame")
    return img[top:top + ch, left:left + cw, :3]


def urn_crop(img: np.ndarray) -> np.ndarray:
    """Crop to the urn and column base, where composited AO actually does something.

    Whole-frame, toggling AO moves this scene by 2.4 of 255, so an uncropped on/off pair prints as
    two identical images and tells the reader the opposite of the truth. Occlusion is concentrated
    where geometry encloses geometry, so the honest composited figure is a crop of such a place
    rather than a wide shot. This window was chosen by scanning quarter-frame crops of the on/off
    difference for the largest mean darkening: it darkens 6.2 of 255, 2.8x the whole frame. The
    caption says it is a crop and says why.
    """
    return crop_window(img, 1600, 513, 640, 342)


def drape_crop(img: np.ndarray) -> np.ndarray:
    """Crop to the gold thread on the blue drape, where composited reflections do the most.

    Same problem as AO and the same fix. Toggling reflections moves the whole frame by 3.3 of 255,
    so an uncropped pair prints as two identical pictures. Six poses were measured and this one, the
    existing grazing view, has the best whole-frame difference of them, so the framing rather than
    the vantage point was what needed changing: within it this window is 11.8, nearly four times the
    frame average and within noise of the best window found anywhere (12.5).

    Worth stating plainly, since it bounds what any reflection figure of this scene can show: the
    reflection buffer returns some specular from every surface and a mirror image from none, so what
    a reader can see is a metallic thread going from flat to glossy, not a recognisable reflection.
    That is a property of Sponza's materials, not of the technique.
    """
    return crop_window(img, 1600, 935, 640, 342)


POST = {
    "ssvsrt_ssao": occlusion_view,
    "ssvsrt_rtao": occlusion_view,
    "ao_off": urn_crop,
    "ao_on": urn_crop,
    "refl_off": drape_crop,
    "refl_rt": drape_crop,
}

# Shots saved from the engine's own render (_qb.CAPTURE_RESOLUTION) instead of the metric-sized image
# run_capture returns: the crops need the pixels, and the shadow pair is read for contact-edge detail.
# Every other figure stays at the metric size, which gen_quality_tables' high-frequency energies assume.
NATIVE = {"shadow_map", "shadow_rt", *(n for n, f in POST.items() if f in (urn_crop, drape_crop))}


def save_png(img: np.ndarray, path: Path):
    from PIL import Image
    arr = np.clip(img[..., :3], 0, 255).astype(np.uint8)
    Image.fromarray(arr, mode="RGB").save(path)


def main() -> int:
    if not EXE.exists():
        print(f"FAIL: {EXE} not found (build Snowstorm-Runtime first)")
        return 1
    tmp = THESIS_DIR / "tools" / ".capture-cache"
    tmp.mkdir(parents=True, exist_ok=True)
    ok = True
    two_torches = REPO_ROOT / TWO_TORCH_SCENE
    world = json.loads((REPO_ROOT / SCENE).read_text(encoding="utf-8"))
    atexit.register(two_torches.unlink, missing_ok=True)  # also after a crash or Ctrl+C
    two_torches.write_text(json.dumps(keep_two_torches(world), indent=2) + "\n", encoding="utf-8")
    frames_by_name = {}  # what image_diffs.compute reads
    by_name = {s[0]: s for s in SHOTS}
    shots = SHOTS + [(f"{n}_repeat", *by_name[n][1:]) for n in REPEATS]
    for name, pose, env, is_ref in shots:
        print(f"capturing {name} ...")
        env_full = {**env, **camera_env(pose)}
        frames = REF_FRAMES if is_ref else TECH_FRAMES
        max_frames = 0 if is_ref else TECH_MAXFRAMES
        if name in MAXFRAMES_OVERRIDE:
            frames, max_frames = 2, MAXFRAMES_OVERRIDE[name]
        img, device = run_capture(env_full, tmp / name, frames, EXE, REPO_ROOT,
                                   180, LAYER_PATH, SCENES.get(name, SCENE), max_frames=max_frames)
        if img is None:
            print(f"  FAIL: {name} capture failed")
            ok = False
            continue
        frames_by_name[f"raw:{name}"] = img
        if name.endswith("_repeat"):
            continue
        if name in NATIVE:
            img = np.load(tmp / f"{name}_ldr.npy")
        out_png = FIG_DIR / f"{name}.png"
        shown = POST[name](img) if name in POST else img
        frames_by_name[f"figure:{name}"] = shown
        save_png(shown, out_png)
        print(f"  OK -> {out_png} (device={device})")

    for name, route_frame, env in ROUTE_SHOTS:
        print(f"capturing {name} (route frame {route_frame}) ...")
        imgs, _poses, device = _qm.run_motion_capture(
            env, tmp / name, EXE, REPO_ROOT, 600, LAYER_PATH, _qm.MOTION_SCENE,
            [route_frame], 700)
        if route_frame not in imgs:
            print(f"  FAIL: {name} route capture failed")
            ok = False
            continue
        out_png = FIG_DIR / f"{name}.png"
        save_png(imgs[route_frame], out_png)
        print(f"  OK -> {out_png} (device={device})")

    if all((FIG_DIR / f"{n}.png").exists() for n in gen_teaser_print.NAMES):
        gen_teaser_print.main(FIG_DIR)

    results = image_diffs.compute(frames_by_name)
    out_json = THESIS_DIR / "tools" / "image_diff_results.json"
    out_json.write_text(json.dumps({"device": device, **results}, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {out_json.name}: {len(results['values'])} numbers, missing: {results['missing'] or 'none'}")

    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
