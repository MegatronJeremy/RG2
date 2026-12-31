#!/usr/bin/env python3
"""No-GPU check of specocc_run.py with stand-ins for perf-bench and quality-bench. Run: python test_specocc_run.py"""
import contextlib
import io
import tempfile
import types
import unittest
from pathlib import Path

import specocc_run as so

SHA = "a" * 40
SOURCE = b"a\r\n\t\t" + so.STATEMENT + b"\r\nb\r\n"


def occluded(repo):
    return so.STATEMENT in (repo / so.SHADER).read_bytes()


def fake_pb(repo, seen):
    pb = types.SimpleNamespace(CONFIGS=[("+gi", {})], DEFAULT_SCENE="s", LAST_FAILURE="")

    def run_config(name, *a):
        seen.append((name, occluded(repo)))
        return {"device": "card", "passes": {}, "totalGpuMs": 9.5 if occluded(repo) else 9.0}

    pb.run_config = run_config
    pb.aggregate_runs = lambda runs: runs[0]
    pb.median = lambda v: sorted(v)[len(v) // 2]
    return pb


def fake_qb(repo, reads_shader=True, fail=False):
    def run_capture(env, *a, **k):
        if fail:
            raise RuntimeError("boom")
        return (4 if occluded(repo) or not reads_shader else 2), "card"

    return types.SimpleNamespace(
        TECHNIQUES={t: {} for t in so.TECHNIQUES}, VIEWPOINTS={"atrium": 0, "floor": 1},
        REF_FRAMES_DEFAULT=400, DEFAULT_SCENE="s", camera_env=lambda pose: {},
        capture_reference=lambda *a, **k: (1, "card", False), run_capture=run_capture,
        flip=lambda a, b: abs(a - b) / 10, psnr=lambda a, b: 30.0 - abs(a - b), ssim=lambda a, b: 0.9)


class SpecOccRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "engine"
        self.out = Path(tmp.name) / "out"
        for app in ("Editor", "Runtime"):
            exe = self.repo / "build" / f"Snowstorm-{app}" / "Debug" / f"Snowstorm-{app}.exe"
            exe.parent.mkdir(parents=True)
            exe.touch()
        (self.repo / so.SHADER).parent.mkdir(parents=True)
        (self.repo / so.SHADER).write_bytes(SOURCE)

    def run_units(self, pb, qb):
        with contextlib.redirect_stdout(io.StringIO()):
            return so.measure(pb, qb, self.repo, self.out, SHA, self.out / "tmp")

    def test_both_arms_see_their_shader_and_it_is_restored(self):
        seen = []
        self.assertEqual(self.run_units(fake_pb(self.repo, seen), fake_qb(self.repo)), 0)
        self.assertTrue(all(occ == (name == "specocc-on") for name, occ in seen))
        self.assertEqual(len(seen), 2 + 2 * so.PAIRS)
        self.assertEqual(so.read_json(self.out / "cost.json")["totalDeltaMs"], 0.5)
        quality = so.read_json(self.out / "quality.json")
        self.assertEqual(quality["viewpoints"]["atrium"]["rtgi-noocc"]["flipAgainstOn"], 0.2)
        self.assertEqual((self.repo / so.SHADER).read_bytes(), SOURCE)

    def test_edit_that_does_not_reach_the_frame_fails(self):
        with self.assertRaisesRegex(RuntimeError, "looks the same"):
            self.run_units(fake_pb(self.repo, []), fake_qb(self.repo, reads_shader=False))
        self.assertFalse((self.out / "quality.json").exists())

    def test_shader_restored_after_a_failed_capture_and_after_a_killed_run(self):
        (self.repo / so.SHADER).write_bytes(SOURCE.replace(so.STATEMENT, so.REMOVED))
        with self.assertRaisesRegex(RuntimeError, "boom"):
            self.run_units(fake_pb(self.repo, []), fake_qb(self.repo, fail=True))
        self.assertEqual((self.repo / so.SHADER).read_bytes(), SOURCE)

    def test_refuses_a_shader_without_the_statement(self):
        (self.repo / so.SHADER).write_bytes(b"other")
        with self.assertRaisesRegex(RuntimeError, "0 times"):
            self.run_units(fake_pb(self.repo, []), fake_qb(self.repo))


if __name__ == "__main__":
    unittest.main()
