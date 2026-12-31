#!/usr/bin/env python3
"""The print crops frame the same content on a smaller capture and never leave the image. No GPU."""
import sys
import unittest

from PIL import Image

sys.dont_write_bytecode = True
from sr_print_figures import PAIRS, source_box

# Sizes a headless run at a 1280x720 window wrote for the pairs.
RUN_SIZES = {"shadow_map": (1280, 720), "ao_off": (337, 180), "refl_off": (337, 180),
             "shadow_hard": (1280, 720)}


class SourceBox(unittest.TestCase):
    def test_reference_size_keeps_the_box(self):
        for _, ref, box, *_ in PAIRS:
            self.assertEqual(source_box(box, ref, ref), box)

    def test_smaller_capture_frames_the_same_content(self):
        for names, ref, box, *_ in PAIRS:
            size = RUN_SIZES[names[0]]
            # Map the scaled box back into reference pixels: within one captured pixel of the original.
            s = size[1] / ref[1]
            x0, y0, x1, y1 = source_box(box, ref, size)
            self.assertTrue(0 <= x0 < x1 <= size[0] and 0 <= y0 < y1 <= size[1], names)
            for got, edge in ((x0, box[0]), (x1, box[2])):
                self.assertAlmostEqual((got - size[0] / 2) / s + ref[0] / 2, edge, delta=1 / s)
            for got, edge in ((y0, box[1]), (y1, box[3])):
                self.assertAlmostEqual(got / s, edge, delta=1 / s)
            white = Image.new("L", size, 255).crop((x0, y0, x1, y1))
            self.assertEqual(white.getextrema(), (255, 255), names)

    def test_box_outside_the_capture_fails(self):
        with self.assertRaises(ValueError):
            source_box((1640, 520, 2160, 960), (2560, 1369), (640, 720))


if __name__ == "__main__":
    unittest.main()
