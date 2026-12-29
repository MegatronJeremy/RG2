#!/usr/bin/env python3
"""No-GPU check of motion_run.py and motion_jod.py: the engine's quality scripts run unchanged (copied to a temp folder),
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

import motion_jod as jod
import motion_run as mr

ENGINE = mr.refl.REPO_ROOT
START = mr.DEFAULT_START_FRAME
SHA = "a" * 40
NOW = datetime.datetime(2026, 12, 29, 12, 0)


def picture(route_frame: int, extra: int = 0) -> np.ndarray:
    """Every route frame is a different picture; extra is a technique's error against the reference."""
    img = np.full((36, 64, 4), 40, np.uint8)
    img[:, (route_frame * 7) % 56:(route_frame * 7) % 56 + 8] = 200
    img[:, :, :3] += np.uint8(extra)
    return img


class FakeRuntime:
    def __init__(self, fault=0, pinned=True, late=(), die=0):
        self.fault, self.pinned, self.late, self.die, self.calls = fault, pinned, late, die, []

    def __call__(self, cmd, env=None, **_):
        self.calls.append(env)
        if len(self.calls) == self.die:     # the machine goes down during this capture
            raise KeyboardInterrupt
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
        out = "Selected GPU [0]: AMD Radeon RX 9060 XT (of 2 candidate(s)).\n"
        if self.pinned:     # late: the numbers (from 1) of the captures whose load outlasts the start frame
            start = START + 12 if len(self.calls) in self.late else env["SS_CAMERA_PATH_START_FRAME"]
            out += f"Camera path: started at renderer frame {start}.\n"
        return types.SimpleNamespace(returncode=0, stdout=out)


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

    def load_qm(self):
        with mock.patch.object(mr.refl, "REPO_ROOT", self.repo):
            qm = mr.refl.load_engine_script("quality-motion")
        qm.qb.CANON_W, qm.qb.CANON_H = 64, 36
        qm.qb.flip = lambda a, b: float(np.mean(np.abs(a - b)) / 255)
        return qm

    def measure(self, runtime, only=None, engine=SHA, start=START):
        """One call of the tool, as a fresh process would be: new engine scripts, the same folders."""
        os.environ.pop("SS_CAMERA_PATH_START_FRAME", None)
        with mock.patch.object(mr.refl, "REPO_ROOT", self.repo), \
                mock.patch("subprocess.run", runtime), contextlib.redirect_stdout(io.StringIO()):
            return mr.measure(self.load_qm(), self.exe, self.repo, self.tmp, start, self.out(), engine, NOW, only)

    def out(self) -> Path:
        return self.tmp / "set"

    def results(self, run: str) -> list:
        return list((self.out() / run).glob("quality-motion-baseline/amd-radeon-rx-9060-xt/*.json"))

    def read(self, name: str) -> dict:
        return json.loads((self.out() / name).read_text())

    def cached(self) -> list:
        return list((self.repo / "Scripts" / ".quality-ref-cache").glob("*.npy"))

    def test_two_complete_runs_in_their_own_folder(self):
        runtime = FakeRuntime()
        self.assertEqual(self.measure(runtime), 0)
        out = self.out()
        for run in ("run1", "run2"):
            self.assertEqual(len(self.results(run)), 11)
            self.assertIn("iterations", self.read(f"{run}/reflection_denoise_results.json"))
            self.assertEqual(len(list((out / run / "png" / "raster").glob("*.png"))), 8)
            self.assertEqual(len(list((out / run / "png" / "reference").glob("*.png"))), 8)
        self.assertTrue(self.read("manifest.json")["complete"])
        self.assertFalse((self.repo / "Scripts" / "quality-motion-baseline").exists())
        self.assertFalse(self.cached())

        # every capture pins the route, and both kinds of frozen capture wait out the start frame
        self.assertEqual({e["SS_CAMERA_PATH_START_FRAME"] for e in runtime.calls}, {str(START)})
        refs = [e for e in runtime.calls if "SS_RENDER_PATHTRACE" in e]
        for e in refs:
            self.assertEqual(int(e["SS_QUALITY_CAPTURE_FRAMES"]), START + int(e["SS_SIM_FREEZE_FRAME"]) + 400)
        for e in runtime.calls:
            if "SS_SIM_FREEZE_FRAME" in e and "SS_RENDER_PATHTRACE" not in e:
                self.assertEqual(int(e["SS_QUALITY_CAPTURE_FRAMES"]), START + int(e["SS_SIM_FREEZE_FRAME"]) + 400)
        # gate 6 references, then 8 per run: no run reuses another's, its units share them
        self.assertEqual(len(refs), 6 + 8 + 8)

    def test_an_interrupted_set_continues_where_it_stopped(self):
        clean = FakeRuntime()
        self.assertEqual(self.measure(clean), 0)
        shutil.rmtree(self.out())
        first = FakeRuntime(die=60)
        with self.assertRaises(KeyboardInterrupt):
            self.measure(first)
        done = sorted(p.relative_to(self.out()).as_posix() for p in (self.out() / "done").rglob("*.json"))
        self.assertTrue(done)
        kept = {p: p.stat().st_mtime_ns for p in self.results("run1")}
        tag = self.read("manifest.json")["tag"]
        self.assertFalse(self.read("manifest.json")["complete"])

        second = FakeRuntime()
        self.assertEqual(self.measure(second), 0)
        self.assertEqual({p: p.stat().st_mtime_ns for p in kept}, kept)
        self.assertEqual(self.read("manifest.json")["tag"], tag)
        self.assertEqual((len(self.results("run1")), len(self.results("run2"))), (11, 11))
        self.assertTrue(self.read("manifest.json")["complete"])
        self.assertLess(len(second.calls), len(clean.calls) - 20)    # the gate and finished units are not redone

        third = FakeRuntime()
        self.assertEqual(self.measure(third), 0)
        self.assertFalse(third.calls)

    def test_one_unit_at_a_time(self):
        with self.assertRaisesRegex(RuntimeError, "gate first"):
            self.measure(FakeRuntime(), only="run1/raster")
        self.assertEqual(self.measure(FakeRuntime(), only="gate"), 0)
        self.assertEqual(self.measure(FakeRuntime(), only="run1/rtgi"), 0)
        self.assertEqual([p.name for p in self.results("run1")], ["rtgi.json"])
        again = FakeRuntime()
        self.assertEqual(self.measure(again, only="run1/rtgi"), 0)
        self.assertFalse(again.calls)
        with self.assertRaisesRegex(RuntimeError, "no unit"):
            self.measure(FakeRuntime(), only="run3/raster")

    def test_a_half_written_reference_is_captured_again(self):
        self.measure(FakeRuntime(), only="gate")
        with self.assertRaises(KeyboardInterrupt):
            self.measure(FakeRuntime(die=4), only="run1/raster")
        self.assertTrue(self.cached())
        for f in self.cached():
            f.write_bytes(b"half")
        self.assertEqual(self.measure(FakeRuntime(), only="run1/raster"), 0)
        self.assertEqual(len(self.results("run1")), 1)

    def test_another_engine_or_start_frame_is_refused(self):
        self.measure(FakeRuntime(), only="gate")
        with self.assertRaisesRegex(RuntimeError, "engine"):
            self.measure(FakeRuntime(), engine="b" * 40)
        with self.assertRaisesRegex(RuntimeError, "start frame"):
            self.measure(FakeRuntime(), start=START + 1)

    def test_the_capture_fault_stops_the_set_at_the_gate_for_good(self):
        self.assertEqual(self.measure(FakeRuntime(fault=1)), 3)
        report = self.read("gate.json")
        self.assertFalse(report["passed"])
        self.assertFalse(any(r["ok"] for r in report["frames"]))
        self.assertFalse((self.out() / "run1").exists())
        again = FakeRuntime()
        self.assertEqual(self.measure(again), 3)
        self.assertEqual(self.measure(again, only="run1/raster"), 3)
        self.assertFalse(again.calls)

    def test_a_gate_that_cannot_see_one_frame_does_not_pass(self):
        with mock.patch(f"{__name__}.picture", lambda f, extra=0: np.full((36, 64, 4), 40 + extra, np.uint8)):
            self.assertEqual(self.measure(FakeRuntime()), 3)
        report = self.read("gate.json")
        self.assertFalse(report["detectsOneFrameOff"])
        self.assertTrue(all(r["ok"] for r in report["frames"]))

    def test_an_engine_that_does_not_log_the_start_is_refused(self):
        runtime = FakeRuntime(pinned=False)
        with self.assertRaises(mr.Unpinned):
            self.measure(runtime)
        self.assertEqual(len(runtime.calls), 1)

    def test_a_late_route_start_repeats_only_that_capture(self):
        clean = FakeRuntime()
        self.assertEqual(self.measure(clean), 0)
        shutil.rmtree(self.out())
        late = FakeRuntime(late=(1, 140))   # a motion capture and a later one
        self.assertEqual(self.measure(late), 0)
        self.assertEqual(len(late.calls), len(clean.calls) + 2)
        self.assertTrue(self.read("manifest.json")["complete"])

    def test_a_route_that_always_starts_late_fails(self):
        runtime = FakeRuntime(late=range(1, 1000))
        with self.assertRaisesRegex(RuntimeError, "motion capture failed"):
            self.measure(runtime)
        self.assertEqual(len(runtime.calls), 3)

    def test_jod_is_computed_from_the_kept_images(self):
        with self.assertRaisesRegex(RuntimeError, "not complete"):
            self.measure(FakeRuntime(), only="gate")
            jod.fill(self.load_qm(), self.out(), jod.CVVDP_VERSION)
        self.assertEqual(self.measure(FakeRuntime()), 0)
        self.assertIsNone(json.loads(self.results("run1")[0].read_text())["cvvdpJod"])

        seen = []

        def predict(test, ref, **kw):
            seen.append((test.copy(), ref.copy(), kw))
            return 9.0, None

        fake = types.SimpleNamespace(cvvdp=lambda **_: types.SimpleNamespace(predict=predict))
        with mock.patch.dict("sys.modules", pycvvdp=fake), contextlib.redirect_stdout(io.StringIO()):
            self.assertRaisesRegex(RuntimeError, "0.5.8", jod.fill, self.load_qm(), self.out(), "0.5.7")
            self.assertEqual(jod.fill(self.load_qm(), self.out(), jod.CVVDP_VERSION), 0)
        self.assertEqual(len(seen), 2 * 11 * 4)
        test, ref, kw = seen[0]
        np.testing.assert_array_equal(test[0], picture(60, 4)[..., :3])
        np.testing.assert_array_equal(ref[1], picture(61)[..., :3])
        self.assertEqual(kw, {"dim_order": "FHWC", "frames_per_second": 60.0})
        for run in ("run1", "run2"):
            self.assertEqual({json.loads(p.read_text())["cvvdpJod"] for p in self.results(run)}, {9.0})

    def test_no_engine_commit_file_no_run(self):
        pin = self.tmp / "motion_engine.txt"
        with self.assertRaisesRegex(RuntimeError, "no run"):
            mr.pinned_engine(pin)
        for bad in ("638503a3", f"{SHA} {SHA}", f"{SHA}\n{SHA}"):
            pin.write_text(bad)
            with self.assertRaisesRegex(RuntimeError, "40-digit"):
                mr.pinned_engine(pin)
        pin.write_text(SHA + "\n")
        self.assertEqual(mr.pinned_engine(pin), SHA)

    def test_a_folder_without_git_fails_with_a_line_for_the_engine_only(self):
        pin = self.tmp / "motion_engine.txt"
        pin.write_text(SHA)
        out = io.StringIO()
        # the ceiling keeps git from finding a repository above the temp folder
        with mock.patch.dict(os.environ, GIT_CEILING_DIRECTORIES=str(self.tmp.resolve().parent)), \
                mock.patch.object(mr, "PIN_FILE", pin), mock.patch.object(mr, "THESIS_DIR", self.tmp), \
                mock.patch.object(mr.refl, "REPO_ROOT", self.repo), contextlib.redirect_stdout(out):
            self.assertEqual(mr.main(["--out", str(self.out())]), 1)
            self.assertEqual(mr.thesis_commit(), "unknown")
        self.assertIn("FAIL: cannot read the git commit", out.getvalue())

    def test_start_frame_bounds(self):
        mr.check_start_frame(START)
        for bad in (100, 500, 1200):
            with self.assertRaises(ValueError):
                mr.check_start_frame(bad)

    def test_the_runner_functions_check_the_start_when_the_exe_is_named_through_a_link(self):
        """The thesis runner calls pin() itself, with its own spelling of the path."""
        link = self.tmp / "link"
        link.symlink_to(self.repo, target_is_directory=True)
        with mock.patch("subprocess.run", FakeRuntime(pinned=False)):
            qm = self.load_qm()
            mr.pin(qm, link / self.exe.relative_to(self.repo), START, ["t"])
            with self.assertRaises(mr.Unpinned):
                qm.subprocess.run([str(self.exe)], env={"SS_QUALITY_CAPTURE_PATH": str(self.tmp / "c"),
                                                        "SS_SIM_FREEZE_FRAME": "60"})


class LinkedEngine(Run):
    """The engine folder is a link to another one, as a Windows junction would be."""

    def setUp(self):
        super().setUp()
        real = self.tmp / "real-engine"
        self.repo.rename(real)
        self.repo.symlink_to(real, target_is_directory=True)


class LinkedBuild(Run):
    """Only the build folder is a link."""

    def setUp(self):
        super().setUp()
        real = self.tmp / "real-build"
        (self.repo / "build").rename(real)
        (self.repo / "build").symlink_to(real, target_is_directory=True)


class LateStartOnATechnique(unittest.TestCase):
    def test_every_layout_refuses_a_technique_whose_route_always_starts_late(self):
        for layout in (Run, LinkedEngine, LinkedBuild):
            with self.subTest(layout.__name__):
                case = layout("test_start_frame_bounds")
                case.setUp()
                try:
                    case.assertEqual(case.measure(FakeRuntime(), only="gate"), 0)
                    with case.assertRaisesRegex(RuntimeError, "quality-motion exited|no result|empty values"):
                        case.measure(FakeRuntime(late=range(1, 1000)), only="run1/raster")
                    case.assertFalse(mr.is_done(case.out(), "run1/raster"))
                finally:
                    case.doCleanups()


if __name__ == "__main__":
    unittest.main()
