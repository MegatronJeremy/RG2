#!/usr/bin/env python3
"""No-GPU check of motion_run.py: the engine's quality scripts run unchanged (copied to a temp folder),
only the Runtime process is faked. Run: python test_motion_run.py"""
import contextlib
import datetime
import io
import json
import os
import shutil
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

import motion_run as mr

ENGINE = mr.refl.REPO_ROOT
START = mr.DEFAULT_START_FRAME


def picture(route_frame: int, extra: int = 0) -> np.ndarray:
    """Every route frame is a different picture; extra is a technique's error against the reference."""
    img = np.full((36, 64, 4), 40, np.uint8)
    img[:, (route_frame * 7) % 56:(route_frame * 7) % 56 + 8] = 200
    img[:, :, :3] += np.uint8(extra)
    return img


class FakeRuntime:
    def __init__(self, fault=0, pinned=True):
        self.fault, self.pinned, self.calls = fault, pinned, []

    def __call__(self, cmd, env=None, **_):
        self.calls.append(env)
        base = Path(env["SS_QUALITY_CAPTURE_PATH"])
        base.parent.mkdir(parents=True, exist_ok=True)
        freeze = env.get("SS_SIM_FREEZE_FRAME")
        if freeze is None:
            frames = [int(f) for f in env["SS_QUALITY_CAPTURE_AT_PATH_FRAMES"].split(",")]
            for f in frames:
                np.save(f"{base}_f{f:06d}_ldr.npy", picture(f + self.fault, 4))
            Path(f"{base}_poses.json").write_text(json.dumps(
                {"frames": [{"frame": f, "camera": [f, 0, 0, 0, 0, 0]} for f in frames]}))
        else:
            np.save(f"{base}_ldr.npy", picture(int(freeze), 0 if "SS_RENDER_PATHTRACE" in env else 4))
        start = env["SS_CAMERA_PATH_START_FRAME"] if self.pinned else 37
        return types.SimpleNamespace(returncode=0, stdout=(
            "Selected GPU [0]: AMD Radeon RX 9060 XT (of 2 candidate(s)).\n"
            f"Camera path: started at renderer frame {start}.\n"))


class Run(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.repo = self.tmp / "engine"
        (self.repo / "Scripts").mkdir(parents=True)
        for name in ("quality-bench.py", "quality-motion.py"):
            shutil.copy(ENGINE / "Scripts" / name, self.repo / "Scripts" / name)
        self.exe = self.repo / "build" / "Snowstorm-Runtime" / "Debug" / "Snowstorm-Runtime.exe"
        self.exe.parent.mkdir(parents=True)
        self.exe.touch()
        route = self.repo / "Projects/Sandbox/assets/camera-paths/sponza-bench.json"
        route.parent.mkdir(parents=True)
        route.write_text("{}")
        env = mock.patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)

    def measure(self, runtime, jod=9.0):
        with mock.patch.object(mr.refl, "REPO_ROOT", self.repo):
            qm = mr.refl.load_engine_script("quality-motion")
            qm.qb.CANON_W, qm.qb.CANON_H = 64, 36
            qm.qb.flip = lambda a, b: float(np.mean(np.abs(a - b)) / 255)
            qm.colorvideovdp = lambda *a: (jod, {})
            with mock.patch("subprocess.run", runtime), contextlib.redirect_stdout(io.StringIO()):
                return mr.measure(qm, self.exe, self.repo, self.tmp, START, self.tmp / "gpu-runs", {},
                                  datetime.datetime(2026, 12, 29, 12, 0))

    def out(self) -> Path:
        (d,) = (self.tmp / "gpu-runs").iterdir()
        self.assertEqual(d.name, "2026-12-29-1200-motion-amd-radeon-rx-9060-xt")
        return d

    def test_two_complete_runs_in_their_own_folder(self):
        runtime = FakeRuntime()
        self.assertEqual(self.measure(runtime), 0)
        out = self.out()
        for run in ("run1", "run2"):
            results = list((out / run).glob("quality-motion-baseline/amd-radeon-rx-9060-xt/*.json"))
            self.assertEqual(len(results), 11)
            self.assertIn("iterations", json.loads((out / run / "reflection_denoise_results.json").read_text()))
        self.assertTrue(json.loads((out / "manifest.json").read_text())["complete"])
        self.assertFalse((self.repo / "Scripts" / "quality-motion-baseline").exists())
        self.assertFalse(list((self.repo / "Scripts" / ".quality-ref-cache").glob("*.npy")))

        # every capture pins the route, and both kinds of frozen capture wait out the start frame
        self.assertEqual({e["SS_CAMERA_PATH_START_FRAME"] for e in runtime.calls}, {str(START)})
        refs = [e for e in runtime.calls if "SS_RENDER_PATHTRACE" in e]
        for e in refs:
            self.assertEqual(int(e["SS_QUALITY_CAPTURE_FRAMES"]), START + int(e["SS_SIM_FREEZE_FRAME"]) + 400)
        for e in runtime.calls:
            if "SS_SIM_FREEZE_FRAME" in e and "SS_RENDER_PATHTRACE" not in e:
                self.assertEqual(int(e["SS_QUALITY_CAPTURE_FRAMES"]), START + int(e["SS_SIM_FREEZE_FRAME"]) + 400)
        # gate 6 references, then 8 per run: no run reuses another's, the filter pair reuses its own run's
        self.assertEqual(len(refs), 6 + 8 + 8)

    def test_the_capture_fault_stops_the_run_at_the_gate(self):
        runtime = FakeRuntime(fault=1)
        self.assertEqual(self.measure(runtime), 3)
        out = self.out()
        report = json.loads((out / "gate.json").read_text())
        self.assertFalse(report["passed"])
        self.assertFalse(any(r["ok"] for r in report["frames"]))
        self.assertFalse((out / "run1").exists())

    def test_a_gate_that_cannot_see_one_frame_does_not_pass(self):
        with mock.patch(f"{__name__}.picture", lambda f, extra=0: np.full((36, 64, 4), 40 + extra, np.uint8)):
            self.assertEqual(self.measure(FakeRuntime()), 3)
        report = json.loads((self.out() / "gate.json").read_text())
        self.assertFalse(report["detectsOneFrameOff"])
        self.assertTrue(all(r["ok"] for r in report["frames"]))

    def test_an_engine_that_does_not_pin_is_refused(self):
        with self.assertRaises(mr.Unpinned):
            self.measure(FakeRuntime(pinned=False))

    def test_empty_jod_fails_the_run(self):
        with self.assertRaisesRegex(RuntimeError, "cvvdpJod"):
            self.measure(FakeRuntime(), jod=None)

    def test_start_frame_bounds(self):
        mr.check_start_frame(START)
        for bad in (100, 500, 1200):
            with self.assertRaises(ValueError):
                mr.check_start_frame(bad)


if __name__ == "__main__":
    unittest.main()
