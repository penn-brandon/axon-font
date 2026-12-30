"""Checks on the built font. Run `python build.py` first.

    python -m unittest discover -s tests
"""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from fontTools.ttLib import TTFont  # noqa: E402

import icons    # noqa: E402
import letters  # noqa: E402

DIST = os.path.join(ROOT, "dist")


class BuiltFont(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ttf = TTFont(os.path.join(DIST, "Axon.ttf"))
        cls.cmap = cls.ttf.getBestCmap()
        cls.ligatures = {}
        for lookup in cls.ttf["GSUB"].table.LookupList.Lookup:
            for sub in lookup.SubTable:
                for first, ligs in sub.ligatures.items():
                    for lig in ligs:
                        cls.ligatures[(first, *lig.Component)] = lig.LigGlyph

    def typed(self, text):
        return tuple(self.cmap[ord(c)] for c in text)

    def test_printable_ascii_is_covered(self):
        missing = [chr(cp) for cp in range(0x20, 0x7F) if cp not in self.cmap]
        self.assertEqual(missing, [])

    def test_every_icon_has_a_code_point_and_a_name_ligature(self):
        with open(os.path.join(DIST, "icons.json")) as fh:
            listed = json.load(fh)
        self.assertEqual(list(listed), list(icons.I))
        for name, cp in listed.items():
            glyph = self.cmap[int(cp, 16)]
            self.assertEqual(self.ligatures[self.typed(f":{name}:")], glyph, name)

    def test_icon_code_points_are_stable(self):
        # Code points are positions in icons.I, so the first icons must never move.
        self.assertEqual(list(icons.I)[:4], ["home", "search", "menu", "close"])

    def test_text_ligatures(self):
        for typed in letters.LIGATURES:
            self.assertIn(self.typed(typed), self.ligatures, typed)

    def test_digits_are_tabular(self):
        widths = {self.ttf["hmtx"][self.cmap[ord(d)]][0] for d in "0123456789"}
        self.assertEqual(len(widths), 1)

    def test_licence_is_in_the_font(self):
        name = self.ttf["name"]
        self.assertIn("penn-brandon", name.getDebugName(0))
        self.assertIn("SIL Open Font License", name.getDebugName(13))

    def test_woff2_stays_small(self):
        self.assertLess(os.path.getsize(os.path.join(DIST, "Axon.woff2")), 12 * 1024)
        TTFont(os.path.join(DIST, "Axon.woff2"))


if __name__ == "__main__":
    unittest.main()
