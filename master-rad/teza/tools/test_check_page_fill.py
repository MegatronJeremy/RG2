#!/usr/bin/env python3
"""Check the PDF reading that check_page_fill.py does itself when poppler is missing.

    py test_check_page_fill.py
"""
from __future__ import annotations

import unittest
import zlib

import check_page_fill


def pdf(packed: dict[int, bytes], plain: dict[int, bytes]) -> bytes:
    """A PDF as pdfTeX lays it out: plain objects, and the rest packed in an object stream."""
    bodies = b"".join(packed.values())
    offsets, at = [], 0
    for number, body in packed.items():
        offsets.append(b"%d %d" % (number, at))
        at += len(body)
    head = b" ".join(offsets) + b"\n"
    stream = zlib.compress(head + bodies)
    out = b"%PDF-1.5\n"
    for number, body in plain.items():
        out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    out += (b"99 0 obj\n<< /Type /ObjStm /N %d /First %d >>\nstream\n%s\nendstream\nendobj\n"
            % (len(packed), len(head), stream))
    return out


class DestinationsTest(unittest.TestCase):
    def test_pages_follow_the_page_tree_and_both_destination_forms(self) -> None:
        data = pdf(
            {1: b"<< /Type /Catalog /Pages 2 0 R >>",
             # Page objects numbered against their order, under a nested tree node.
             2: b"<< /Type /Pages /Kids [3 0 R 6 0 R] >>",
             3: b"<< /Type /Pages /Kids [5 0 R 4 0 R] >>",
             4: b"<< /Type /Page >>", 5: b"<< /Type /Page >>", 6: b"<< /Type /Page >>",
             7: b"<< /Names [(chapter.1) 8 0 R (page.1) 10 0 R (appendix*.2) 9 0 R] >>"},
            {8: b"[4 0 R /XYZ 71 769 null]", 9: b"<< /D [6 0 R /Fit] >>"})
        self.assertEqual(check_page_fill.pdf_dests(data), {"chapter.1": 2, "appendix*.2": 3})

    def test_a_file_without_a_catalog_is_an_error(self) -> None:
        with self.assertRaises(ValueError):
            check_page_fill.pdf_dests(b"not a PDF")


if __name__ == "__main__":
    unittest.main()
