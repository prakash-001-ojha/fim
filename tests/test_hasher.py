import unittest
import tempfile
import os
from src.core.hasher import compute_file_hash


class TestHasher(unittest.TestCase):
    def test_hash_consistency(self):
        with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
            f.write("hello world")
            tmpname = f.name

        h1 = compute_file_hash(tmpname)
        h2 = compute_file_hash(tmpname)

        self.assertEqual(h1, h2)
        os.unlink(tmpname)


if __name__ == "__main__":
    unittest.main()
