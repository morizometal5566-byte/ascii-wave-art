import os
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wavart  # noqa: E402


class WavArtTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.wav = os.path.join(cls.tmp.name, "demo.wav")
        wavart.demo_wav(cls.wav, seconds=1.0, rate=8000)
        cls.samples, cls.rate = wavart.load_mono(cls.wav)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_goertzel_finds_tone(self):
        import math
        rate = 8000
        tone = [math.sin(2 * math.pi * 1000 * i / rate) for i in range(800)]
        self.assertGreater(wavart.goertzel(tone, rate, 1000), 10 * wavart.goertzel(tone, rate, 3000))

    def test_wave_dimensions(self):
        lines = wavart.ascii_wave(self.samples, 60, 11).splitlines()
        self.assertEqual(len(lines), 11)
        self.assertTrue(all(len(line) == 60 for line in lines))

    def test_spectro(self):
        out = wavart.ascii_spectro(self.samples, self.rate, 40, 8)
        self.assertEqual(len(out.splitlines()), 8)

    def test_poster_is_valid_svg_and_escapes_title(self):
        svg = wavart.svg_poster(self.samples, self.rate, title="<b>&", seed=1)
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertNotIn("<b>", svg)

    def test_bad_file(self):
        bad = os.path.join(self.tmp.name, "bad.wav")
        Path(bad).write_bytes(b"not a wav")
        self.assertEqual(wavart.main(["wave", bad]), 2)


if __name__ == "__main__":
    unittest.main()
