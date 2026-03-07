import unittest
from src.core.models import FileRecord
from src.core.reporter import IntegrityChecker


class TestReporter(unittest.TestCase):
    def test_compare_detects_added_modified_deleted(self):
        baseline = [
            FileRecord("a.txt", "hash1", 100.0, 10),
            FileRecord("b.txt", "hash2", 100.0, 20),
        ]

        current = [
            FileRecord("a.txt", "changed_hash", 200.0, 10),
            FileRecord("c.txt", "hash3", 300.0, 30),
        ]

        changes = IntegrityChecker.compare(baseline, current)

        self.assertEqual(len(changes["added"]), 1)
        self.assertEqual(changes["added"][0].path, "c.txt")

        self.assertEqual(len(changes["modified"]), 1)
        self.assertEqual(changes["modified"][0][0].path, "a.txt")

        self.assertEqual(len(changes["deleted"]), 1)
        self.assertEqual(changes["deleted"][0].path, "b.txt")


if __name__ == "__main__":
    unittest.main()
