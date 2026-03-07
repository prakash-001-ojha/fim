import unittest
import tempfile
import os
from src.core.file_scanner import FileScanner


class TestScanner(unittest.TestCase):
    def test_scan_directory_finds_file(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            filepath = os.path.join(tmpdir, "sample.txt")
            with open(filepath, "w") as f:
                f.write("test content")

            scanner = FileScanner()
            result = scanner.scan_directory(tmpdir)
            items = result.items()

            self.assertTrue(any(path == filepath for path, record in items))


if __name__ == "__main__":
    unittest.main()
