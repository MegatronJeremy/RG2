#!/usr/bin/env python3
"""No-GPU check of ddgi_run.py with stand-ins for perf-bench and quality-bench. Run: python test_ddgi_run.py"""
import contextlib
import io
import tempfile
import types
import unittest
from pathlib import Path

import ddgi_run as dr

SHA = "a" * 40


def fake_pb(ignores_switch=False):
    pb = types.SimpleNamespace(CONFIGS=[("+gi", {"SS_RENDER_GI_MODE": "2"})], DEFAULT_SCENE="s", LAST_FAILURE="",
                               calls=[])

    def run_config(name, env, *a):
        pb.calls.append(name)
        on = env.get("SS_RENDER_DDGI") == "1" and not ignores_switch
        passes = {"GI": {"avgMs": 1.0}}
        if on:
            passes["DDGITrace"] = {"avgMs": 0.5}
        return {"device": "card", "passes": passes, "totalGpuMs": 9.5 if on else 9.0}

    pb.run_config = run_config
    pb.aggregate_runs = lambda runs: runs[0]
    pb.median = lambda v: sorted(v)[len(v) // 2]
    return pb


def fake_qb(ignores_switch=False, noise=0.0):
    """noise: how much each capture differs from the one before it, as on a GPU."""
    taken = []

    def run_capture(env, *a, **k):
        taken.append(env)
        image = 2 if env.get("SS_RENDER_DDGI") == "1" and not ignores_switch else 4
        return image + noise * len(taken), "card"

    return types.SimpleNamespace(
        TECHNIQUES={"rtgi": {"A": "1"}, "all-rt": {"B": "1"}}, VIEWPOINTS={"atrium": 0, "floor": 1},
        REF_FRAMES_DEFAULT=400, DEFAULT_SCENE="s", camera_env=lambda pose: {},
        capture_reference=lambda *a, **k: (1, "card", False), run_capture=run_capture,
        flip=lambda a, b: abs(a - b) / 10, psnr=lambda a, b: 30.0 - abs(a - b), ssim=lambda a, b: 0.9)


class DdgiRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / "engine"
        self.out = Path(tmp.name) / "out"
        for app in ("Editor", "Runtime"):
            exe = self.repo / "build" / f"Snowstorm-{app}" / "Debug" / f"Snowstorm-{app}.exe"
            exe.parent.mkdir(parents=True)
            exe.touch()

    def run_units(self, pb, qb, only=None, engine=SHA):
        with contextlib.redirect_stdout(io.StringIO()):
            return dr.measure(pb, qb, self.repo, self.out, engine, self.repo / "tmp", only)

    def test_both_units_and_their_numbers(self):
        pb = fake_pb()
        self.assertEqual(self.run_units(pb, fake_qb()), 0)
        cost, quality = dr.read_json(self.out / "cost.json"), dr.read_json(self.out / "quality.json")
        self.assertAlmostEqual(cost["totalDeltaMs"], 0.5)
        self.assertEqual(len(cost["runs"]["on"]), dr.PAIRS)
        self.assertEqual(len(pb.calls), 2 * dr.PAIRS + 2)      # the warm-ups are not kept
        self.assertAlmostEqual(quality["mean"]["rtgi"]["flip"], 0.3)
        self.assertAlmostEqual(quality["mean"]["rtgi+ddgi"]["flip"], 0.1)
        self.assertEqual(quality["mean"]["rtgi-repeat"], quality["mean"]["rtgi"])
        self.assertAlmostEqual(quality["viewpoints"]["floor"]["all-rt+ddgi"]["flipAgainstOff"], 0.2)

    def test_a_switch_without_effect_fails(self):
        for unit, pb, qb in (("cost", fake_pb(True), fake_qb()), ("quality", fake_pb(), fake_qb(True))):
            with self.assertRaises(RuntimeError):
                self.run_units(pb, qb, unit)
            self.assertFalse((self.out / f"{unit}.json").exists())

    def test_noisy_captures(self):
        # 1e-5: a bit above the floor, below MIN_EFFECT. 0.01: a large spread, the factor decides.
        for noise in (1e-5, 0.01):
            with self.assertRaisesRegex(RuntimeError, "no effect seen"):
                self.run_units(fake_pb(), fake_qb(True, noise), "quality")
            self.assertFalse((self.out / "quality.json").exists())
        self.run_units(fake_pb(), fake_qb(noise=0.01), "quality")
        views = dr.read_json(self.out / "quality.json")["viewpoints"]
        self.assertGreater(views["atrium"]["rtgi-repeat"]["flipAgainstFirst"], 0)

    def test_another_adapter_stops_the_unit_at_its_first_run(self):
        self.run_units(fake_pb(), fake_qb(), "quality")
        data = dr.read_json(self.out / "quality.json")
        dr.write_json(self.out / "quality.json", {**data, "device": "other card"})
        pb = fake_pb()
        with self.assertRaises(RuntimeError):
            self.run_units(pb, fake_qb(), "cost")
        self.assertEqual(len(pb.calls), 1)

    def test_done_unit_is_kept_and_another_engine_refused(self):
        self.run_units(fake_pb(), fake_qb(), "cost")
        pb = fake_pb()
        self.run_units(pb, fake_qb(), "cost")
        self.assertEqual(pb.calls, [])
        with self.assertRaises(RuntimeError):
            self.run_units(fake_pb(), fake_qb(), engine="b" * 40)


if __name__ == "__main__":
    unittest.main()
