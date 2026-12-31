#!/usr/bin/env python3
"""No-GPU check of gen_ddgi_tables.py on results that ddgi_run.py writes over stand-in engine scripts (made-up
numbers, in a temporary folder). Run: python test_gen_ddgi_tables.py"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import ddgi_run as dr
import gen_ddgi_tables as gen
from test_ddgi_run import SHA, fake_pb, fake_qb


class GenDdgiTables(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.results = root / "run"
        repo = root / "engine"
        for app in ("Editor", "Runtime"):
            exe = repo / "build" / f"Snowstorm-{app}" / "Debug" / f"Snowstorm-{app}.exe"
            exe.parent.mkdir(parents=True)
            exe.touch()
        pb = fake_pb()
        run_config = pb.run_config
        pb.run_config = lambda *a: {**run_config(*a), "width": 1920, "height": 1080}
        with contextlib.redirect_stdout(io.StringIO()):
            dr.measure(pb, fake_qb(noise=1e-6), repo, self.results, SHA, repo / "tmp")
        self.data = root / "latex" / "data"
        patch = mock.patch.object(gen, "DATA", self.data)
        patch.start()
        self.addCleanup(patch.stop)

    def gen(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gen.main(["--run", str(self.results), *args])
        return code, out.getvalue()

    def read(self, name, sr=False):
        return (self.data.parents[1] / ("latex-sr" if sr else "latex") / "data" / name).read_text(encoding="utf-8")

    def edit(self, name, change):
        path = self.results / name
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data))

    def test_numbers_of_both_editions(self):
        self.assertEqual(self.gen()[0], 0)
        macros, sr = self.read("ddgi-macros.tex"), self.read("ddgi-macros.tex", sr=True)
        for name, value in (("Adapter", "card"), ("Engine", "aaaaaaaa"), ("Width", "1920"), ("Pairs", "5"),
                            ("MsDelta", "0.500"), ("MsDeltaMin", "0.500"), ("MsPasses", "0.500"),
                            ("FlipRtgi", "0.3000"), ("FlipRtgiProbes", "0.1000"), ("PsnrRtgi", "27.00")):
            self.assertIn(rf"\newcommand{{\ddgi{name}}}{{{value}}}", macros)
        self.assertIn(r"\newcommand{\ddgiMsDelta}{0{,}500}", sr)
        self.assertIn(r"RT GI + probes & 0.1000 & 29.00 & 0.9000 \\", self.read("ddgi-quality.tex"))
        self.assertIn(r"RT GI + probe & 0{,}1000 & 29{,}00 & 0{,}9000 \\", self.read("ddgi-quality.tex", sr=True))
        self.assertIn(r"\texttt{DDGITrace} & 0.500 \\", self.read("ddgi-cost.tex"))
        self.assertIn("cela slika sa probama & 9{,}500", self.read("ddgi-cost.tex", sr=True))

    def test_spread_per_pair_and_a_negative_difference(self):
        self.edit("cost.json", lambda d: d.update(totalDeltaMsPerPair=[-0.2, 0.1, 0.7], totalDeltaMs=0.1))
        self.assertEqual(self.gen()[0], 0)
        macros = self.read("ddgi-macros.tex")
        self.assertIn(r"\ddgiMsDeltaMin}{\ensuremath{-}0.200}", macros)
        self.assertIn(r"\ddgiMsDeltaMax}{0.700}", macros)

    def test_check_writes_nothing(self):
        self.assertEqual(self.gen("--check")[0], 1)
        self.assertFalse(self.data.exists())
        self.gen()
        self.assertEqual(self.gen("--check")[0], 0)
        self.edit("cost.json", lambda d: d.update(totalDeltaMs=0.6))
        self.assertEqual(self.gen("--check")[0], 1)

    def test_a_missing_file_or_field_fails_and_writes_nothing(self):
        def drop(name, *path):
            def change(d):
                for key in path[:-1]:
                    d = d[key]
                del d[path[-1]]
            return name, change

        cases = [drop("manifest.json", "engine"), drop("manifest.json", "build"), drop("cost.json", "device"),
                 drop("cost.json", "totalDeltaMsPerPair"), drop("cost.json", "on", "totalGpuMs"),
                 drop("cost.json", "off", "width"), drop("cost.json", "on", "passes", "DDGITrace"),
                 drop("quality.json", "mean", "all-rt+ddgi"), drop("quality.json", "refFrames"),
                 drop("quality.json", "viewpoints", "floor", "rtgi+ddgi", "ssim"),
                 drop("quality.json", "viewpoints", "floor", "rtgi-repeat", "flipAgainstFirst"),
                 ("quality.json", lambda d: d.update(device="another card")),
                 ("quality.json", lambda d: d["mean"]["rtgi"].update(psnr=float("nan")))]
        for name, change in cases:
            original = (self.results / name).read_text()
            self.edit(name, change)
            code, out = self.gen()
            self.assertEqual((code, out[:5]), (1, "FAIL:"), out)
            self.assertFalse(self.data.exists())
            (self.results / name).write_text(original)
        for name in ("manifest.json", "cost.json", "quality.json"):
            original = (self.results / name).read_text()
            (self.results / name).unlink()
            code, out = self.gen()
            self.assertEqual(code, 1)
            self.assertIn(name, out)
            (self.results / name).write_text(original)


if __name__ == "__main__":
    unittest.main()
