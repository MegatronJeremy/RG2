#!/usr/bin/env python3
"""No-GPU check of gen_quality_tables.py --motion-set over a set written by motion_run.py itself (the fake
Runtime of test_motion_run.py). Run: python test_motion_set.py"""
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

import gen_quality_tables as gen
import motion_set
import test_motion_run as tmr


class MotionSet(unittest.TestCase):
    def setUp(self):
        self.case = tmr.Run("test_start_frame_bounds")
        self.case.setUp()
        self.addCleanup(self.case.doCleanups)
        self.assertEqual(self.case.measure(tmr.FakeRuntime()), 0)
        self.out = self.case.out()

    def edit(self, rel: str, change) -> None:
        path = self.out / rel
        record = json.loads(path.read_text())
        change(record)
        path.write_text(json.dumps(record))

    def result(self, run: str, technique: str) -> str:
        return f"{run}/quality-motion-baseline/amd-radeon-rx-9060-xt/{technique}.json"

    def fill_jod(self, value=9.0) -> None:
        for run in ("run1", "run2"):
            for technique in gen.MOTION_LABELS:
                self.edit(self.result(run, technique), lambda r: r.update(
                    cvvdpJod=value, cvvdpPerProbe=dict.fromkeys(motion_set.PROBES, value)))

    def load(self, **kw) -> dict:
        return motion_set.load(self.out, gen.MOTION_LABELS, **kw)

    def test_refused_sets(self):
        with self.assertRaisesRegex(motion_set.BadSet, "cvvdpJod"):
            self.load()
        self.fill_jod()
        self.load()
        self.edit(self.result("run2", "ssr"), lambda r: r["cvvdpPerProbe"].pop("strafe"))
        with self.assertRaisesRegex(motion_set.BadSet, "run2/ssr: missing cvvdpJod at strafe"):
            self.load()
        self.edit(self.result("run2", "ssr"), lambda r: r.update(tflip=None))
        with self.assertRaisesRegex(motion_set.BadSet, "tflip"):
            self.load(omit_jod=True)
        (self.out / self.result("run2", "ssr")).unlink()
        with self.assertRaisesRegex(motion_set.BadSet, r"missing \['ssr'\]"):
            self.load(omit_jod=True)
        self.edit("manifest.json", lambda m: m.update(complete=False))
        with self.assertRaisesRegex(motion_set.BadSet, "complete"):
            self.load(omit_jod=True)

    def test_run1_is_printed_and_run2_sets_the_floor(self):
        self.fill_jod()
        self.edit(self.result("run1", "rtgi"), lambda r: r.update(tflip=0.5, cvvdpJod=7.0))
        self.edit(self.result("run2", "rtgi"), lambda r: r.update(tflip=0.53, cvvdpJod=7.25))
        self.edit(self.result("run2", "ssr"), lambda r: r["perPair"][0].update(tflip=r["perPair"][0]["tflip"] + 0.2))
        runs = self.load()
        self.assertAlmostEqual(motion_set.floors(runs)["tflip"], 0.03)
        self.assertAlmostEqual(motion_set.floors(runs)["cvvdpJod"], 0.25)
        self.assertAlmostEqual(motion_set.probe_floors(runs)["tflip"], 0.2)
        out = gen.build("en", runs)
        self.assertIn("RT GI", out["motion.tex"])
        self.assertIn("0.5000", out["motion.tex"])
        self.assertNotIn("0.5300", out["motion.tex"])
        macros = out["quality-macros.tex"]
        for line in (r"\newcommand{\mFloorTflip}{0.0300}", r"\newcommand{\mFloorJod}{0.25}",
                     r"\newcommand{\mFloorProbeTflip}{0.2000}", r"\newcommand{\mRtGiJod}{7.00}",
                     r"\newcommand{\mAdapter}{AMD Radeon RX 9060 XT}", r"\newcommand{\mEngine}{aaaaaaaa}"):
            self.assertIn(line, macros)
        serbian = gen.build("sr", runs)
        self.assertIn("RT GI", serbian["motion.tex"])

    def test_omitted_jod_drops_column_and_macros(self):
        runs = self.load(omit_jod=True)
        for lang in ("en", "sr"):
            out = gen.build(lang, runs)
            self.assertIn(r"\begin{tabular}{lrrr}", out["motion.tex"])
            self.assertNotIn("JOD", out["motion.tex"])
            self.assertNotIn("Jod", out["quality-macros.tex"])
            rows = [r for r in out["motion.tex"].splitlines() if r.endswith(r"\\")]
            self.assertEqual({r.count("&") for r in rows}, {3})

    def test_summary(self):
        self.fill_jod()
        scores = {"raster": (0.30, 0.30), "rtgi": (0.20, 0.21), "ssgi": (0.205, 0.205)}
        for technique, pair in scores.items():
            for run, value in zip(("run1", "run2"), pair):
                self.edit(self.result(run, technique), lambda r: r.update(flip=value))
        runs = self.load()
        old = {t: dict(runs["run1"][t]) for t in runs["run1"]}
        old["raster"]["flip"] = 0.1     # was the best, now the worst
        text = motion_set.summary(runs, old)
        flip = text.split("== FLIP")[1].split("== tFLIP")[0]
        self.assertIn("floor 0.0100", flip)
        self.assertIn("rtgi ~ ssgi", flip)
        self.assertIn("raster/rtgi ABOVE floor", flip)
        self.assertIn("run1 quality-motion all-rt", text)

    def test_command_line_and_pin_file(self):
        def run(*argv):
            text = io.StringIO()
            with mock.patch.object(sys, "argv", ["gen", *argv]), contextlib.redirect_stdout(text):
                try:
                    return gen.main(), text.getvalue()
                except SystemExit as e:
                    return e.code, text.getvalue()

        self.assertIn("cvvdpJod", run("--check", "--motion-set", str(self.out))[0])
        code, text = run("--check", "--motion-set", str(self.out), "--omit-jod")
        self.assertEqual(code, 1)       # the committed tables are not this set's
        self.assertIn("motion.tex", text.split("STALE: ")[1])
        pin = self.case.tmp / "motion_set.txt"
        with mock.patch.object(gen, "MOTION_SET", pin):
            pin.write_text(f"{self.out} omit-jod\n")
            self.assertEqual(run("--check"), (1, text))
            pin.write_text(f"{self.out} nojod\n")
            self.assertIn("FAIL", run("--check")[0])


if __name__ == "__main__":
    unittest.main()
