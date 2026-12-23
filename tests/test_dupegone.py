import tempfile
import unittest
from pathlib import Path

from dupegone.scanner import scan
from dupegone.utils import human_size, parse_size


class TestUtils(unittest.TestCase):
    def test_human_size(self):
        self.assertEqual(human_size(0), "0 B")
        self.assertEqual(human_size(1023), "1023 B")
        self.assertTrue(human_size(2048).endswith("KB"))

    def test_parse_size(self):
        self.assertEqual(parse_size("512KB"), 512 * 1024)
        self.assertEqual(parse_size("2MB"), 2 * 1024**2)
        self.assertEqual(parse_size("1GB"), 1024**3)
        self.assertEqual(parse_size("4096"), 4096)


class TestScan(unittest.TestCase):
    def _make_tree(self, root: Path) -> None:
        (root / "a.bin").write_bytes(b"x" * 2000)
        (root / "b.bin").write_bytes(b"x" * 2000)  # duplicate of a.bin
        (root / "c.bin").write_bytes(b"y" * 4000)  # unique, larger

    def test_detects_duplicates_and_recoverable(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._make_tree(root)
            result = scan([root], min_size=1, big_top=10)

            self.assertEqual(result.scanned_count, 3)
            self.assertEqual(len(result.duplicates), 1)

            group = result.duplicates[0]
            self.assertEqual(group.count, 2)
            self.assertEqual(group.size, 2000)
            self.assertEqual(group.recoverable, 2000)

    def test_big_files_sorted_descending(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self._make_tree(root)
            result = scan([root], min_size=1, big_top=10)
            self.assertEqual(result.big_files[0].size, 4000)
            self.assertEqual(result.big_files[0].path, str(root / "c.bin"))

    def test_no_duplicates_when_unique(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "a.bin").write_bytes(b"x" * 100)
            (root / "b.bin").write_bytes(b"y" * 200)
            result = scan([root], min_size=1)
            self.assertEqual(result.duplicates, [])

    def test_skips_ignored_dir(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            ignored = root / "node_modules"
            ignored.mkdir()
            (ignored / "a.bin").write_bytes(b"x" * 2000)
            (ignored / "b.bin").write_bytes(b"x" * 2000)
            result = scan([root], min_size=1)
            self.assertEqual(result.scanned_count, 0)


if __name__ == "__main__":
    unittest.main()
