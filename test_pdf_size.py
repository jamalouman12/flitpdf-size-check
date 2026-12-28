import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from pdf_size import check, parse_limit


class SizeTests(unittest.TestCase):
    def test_units(self):
        self.assertEqual(parse_limit("1.5 MB"), 1500000)
        self.assertEqual(parse_limit("2KiB"), 2048)

    def test_boundaries(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "demo.pdf"
            path.write_bytes(b"%PDF-1.7" + bytes(242))
            self.assertEqual(check(path, 250), ("OK", 250, 0, 0))
            self.assertEqual(check(path, 200), ("OVER", 250, 50, 20))

    def test_missing_header(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.pdf"
            path.write_bytes(b"example")
            with self.assertRaises(ValueError):
                check(path, 100)
