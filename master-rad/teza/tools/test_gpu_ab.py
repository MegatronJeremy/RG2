#!/usr/bin/env python3
"""No-GPU check of repeatability_floors.py and reflection_denoise_ab.py: the engine modules are real, only
their capture functions are replaced by synthetic images. Run: python test_gpu_ab.py"""
import tempfile
import unittest
from pathlib import Path

import numpy as np

import reflection_denoise_ab as refl
import repeatability_floors as rep

BASE = np.tile(np.linspace(20, 220, 64)[None, :, None], (64, 1, 4))


class Floors(unittest.TestCase):
    def test_largest_absolute_difference_per_metric(self):
        a = {"v/x": {"flip": 0.10, "psnr": 20.0, "ssim": 0.70}, "v/y": {"flip": 0.20, "psnr": 25.0, "ssim": 0.80}}
        b = {"v/x": {"flip": 0.097, "psnr": 20.01, "ssim": 0.701}, "v/y": {"flip": 0.201, "psnr": 24.95, "ssim": 0.80}}
        f = rep.floors(a, b)
        self.assertAlmostEqual(f["flip"]["floor"], 0.003)
        self.assertEqual(f["flip"]["at"], "v/x")
        self.assertAlmostEqual(f["psnr"]["floor"], 0.05)
        self.assertEqual(f["psnr"]["at"], "v/y")
        self.assertAlmostEqual(f["ssim"]["floor"], 0.001)

    def test_mismatched_captures_are_refused(self):
        with self.assertRaises(ValueError):
            rep.floors({"v/x": {}}, {"v/y": {}})

    def test_matrix_is_fifteen_captures(self):
        qb = rep.load_engine_script("quality-bench")
        qb.run_capture = lambda *a, **k: (BASE.copy(), "gpu")
        qb.flip = lambda a, b: float(np.mean(np.abs(a - b)) / 255)
        scores, device = rep.capture_matrix(qb, {vp: BASE for vp in qb.VIEWPOINTS}, Path("x"), Path("y"), Path("z"))
        self.assertEqual((len(scores), device), (15, "gpu"))


def fake_motion(pose_offset=0.0, flip_fails_after=None):
    """quality-motion with synthetic captures. The second arm's poses are moved by pose_offset; FLIP
    returns None from call number flip_fails_after on, like the engine's after a failed evaluate."""
    qm = refl.load_engine_script("quality-motion")
    seen, calls = [], []

    def capture(env, out_base, exe, root, timeout, layer, scene, frames, maxframes):
        seen.append((env, scene))
        off = 2.0 if env["SS_RENDER_REFLECTIONS_DENOISE_ITERATIONS"] == "0" else 4.0
        dx = pose_offset if len(seen) > 1 else 0.0
        poses = {f: {"pos": [f + dx, 0.0, 0.0], "rot": [0.0, 0.0, 0.0]} for f in frames}
        return {f: BASE + off for f in frames}, poses, "gpu"

    def flip(a, b):
        calls.append(1)
        if flip_fails_after is not None and len(calls) > flip_fails_after:
            return None
        return float(np.mean(np.abs(a - b)) / 255)

    qm.run_motion_capture = capture
    qm.capture_motion_reference = lambda *a, **k: (BASE.copy(), "gpu", False)
    qm.qb.flip = flip
    return qm, seen, calls


def measure(qm):
    with tempfile.TemporaryDirectory() as tmp:
        return refl.measure(qm, Path("x"), Path("y"), Path(tmp))


class ReflectionAB(unittest.TestCase):
    def test_arms_differ_only_in_iterations_and_score_against_reference(self):
        qm, seen, _ = fake_motion()
        r = measure(qm)
        self.assertAlmostEqual(r["iterations"]["0"]["flip"], 2 / 255)
        self.assertAlmostEqual(r["iterations"]["3"]["flip"], 4 / 255)
        self.assertGreater(r["iterations"]["0"]["psnr"], r["iterations"]["3"]["psnr"])
        # SkyNet's run refuses a result file with an empty value
        self.assertTrue(all(v is not None for arm in r["iterations"].values()
                            for row in arm["perFrame"] for v in row.values()))
        (a, scene), (b, _), (again, _) = seen
        self.assertEqual(again, a)
        self.assertEqual({k for k in a if a[k] != b[k]}, {"SS_RENDER_REFLECTIONS_DENOISE_ITERATIONS"})
        self.assertTrue(scene.endswith("Sponza-Motion.world"))

    def test_repeat_is_scored_from_its_own_capture(self):
        qm, seen, _ = fake_motion()
        capture = qm.run_motion_capture

        def drifting(*args):
            imgs, poses, device = capture(*args)
            return ({f: img + 1 for f, img in imgs.items()} if len(seen) == 3 else imgs), poses, device

        qm.run_motion_capture = drifting
        r = measure(qm)
        self.assertAlmostEqual(r["iterations"]["0"]["flip"], 2 / 255)
        self.assertAlmostEqual(r["repeatOfFirstArm"]["flip"], 3 / 255)

    def test_pose_tolerance_is_quality_motions(self):
        measure(fake_motion(pose_offset=1e-6)[0])
        with self.assertRaisesRegex(RuntimeError, "different route poses"):
            measure(fake_motion(pose_offset=1e-3)[0])

    def test_flip_failing_partway_is_refused(self):
        qm, _, calls = fake_motion()
        measure(qm)
        total = len(calls)
        for good in (total // 2 + 3, total - 1):  # inside the second arm; its very last call
            with self.assertRaisesRegex(RuntimeError, "FLIP unavailable"):
                measure(fake_motion(flip_fails_after=good)[0])


if __name__ == "__main__":
    unittest.main()
