"""Check the archived DC model links and the ten DTMF templates silently."""
import cmath
from functools import lru_cache
import math
from pathlib import Path
import re
import unittest
from urllib.parse import unquote
import xml.etree.ElementTree as ET
import zipfile


ROOT = Path(__file__).resolve().parents[1]


class CourseModelTests(unittest.TestCase):
    def test_dc_model_entries(self):
        course = next(ROOT.glob("Year3-*/*/*-Motor-Drives-and-Motion-Control"))
        page = (course / "README.md").read_text(encoding="utf-8-sig")
        self.assertNotIn("[DC_Motor_Open_Loop_Control.slx](", page)
        links = re.findall(r"(R\d{4}[ab]) — \[dc1_op[^\]]+\]\(([^)]+)\)", page)
        self.assertEqual(sorted(version for version, _ in links), ["R2016a", "R2023b"])
        self.assertIn("TeN = 20.46;", page)
        for version, link in links:
            with zipfile.ZipFile(course / unquote(link)) as archive:
                self.assertIsNone(archive.testzip())
                nodes = [el for name in archive.namelist() if name.endswith(".xml")
                         for el in ET.fromstring(archive.read(name)).iter()]
                self.assertIn(version, [el.text for el in nodes if el.tag.lower().endswith("release")])
                load = next(el for el in nodes if el.get("Name") == "Load torque")
                amps = next(el.text for el in load.iter() if el.get("Name") == "e")
                scale = "TeN" if version == "R2016a" else "20.46"
                self.assertEqual(amps, "[1, 0.75, 0.5, 0.25, 0.1]*" + scale)
                self.assertTrue(any(el.get("Name") == "SourceBlock" and
                                    (el.text or "").endswith("/DC Machine") for el in nodes))

    def test_keypad(self):
        script = next(ROOT.glob("Year2-*/*/*-Signals-and-Systems/*/*/DTMF_Codec.m"))
        code = script.read_text(encoding="utf-8-sig")
        rows = re.search(r"tone_hz = \[(.*?)\];", code, re.S)[1]
        pairs = [tuple(map(int, row.split(","))) for row in rows.split(";")]
        self.assertEqual(pairs, [(941, 1336)] + [(r, c) for r in (697, 770, 852)
                                                 for c in (1209, 1336, 1477)])
        self.assertIn("frequencies = (2 * pi / fs) * tone_hz;", code)
        self.assertIn("fs = 8000;", code)
        self.assertIn("n = 0:1000;", code)
        self.assertEqual(code.count("abs(fft(signal, 2048))"), 2)
        self.assertEqual(code.count("< peak_tolerance"), 4)
        tolerance = float(re.search(r"peak_tolerance = (\d+);", code)[1])
        self.assertEqual(tolerance, 10)

        # Direct DFT of a finite sine via geometric sums, independent of MATLAB.
        def geometric(f):
            n = 1001
            z = cmath.exp(2j * math.pi * f)
            return n if abs(1 - z) < 1e-12 else (1 - z ** n) / (1 - z)

        @lru_cache(None)
        def sine(hz, k):
            return (geometric(hz / 8000 - k / 2048)
                    - geometric(-hz / 8000 - k / 2048)) / 2j

        keys = set()
        for lo, hi in pairs:
            mag = [abs(sine(lo, k) + sine(hi, k)) for k in range(400)]
            peaks = []
            for band in (mag[:250], mag[249:400]):
                top = max(band)
                peaks.append(tuple(k for k, a in enumerate(band) if top - a < tolerance))
            keys.add(tuple(peaks))
        self.assertEqual(len(keys), 10)


if __name__ == "__main__":
    unittest.main()
