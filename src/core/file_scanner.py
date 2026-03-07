import os
from .hasher import compute_file_hash, get_file_metadata
from .models import FileRecord
from ..data_structures.hash_table import HashTable


class FileScanner:
    def __init__(self, ignore_dirs=None, ignore_files=None):
        self.ignore_dirs = ignore_dirs or [".git", "__pycache__", "venv", ".venv"]
        self.ignore_files = ignore_files or ["baseline.json", "baseline.db"]

    def scan_directory(self, root_path):
        ht = HashTable()

        for dirpath, dirnames, filenames in os.walk(root_path):
            dirnames[:] = [d for d in dirnames if d not in self.ignore_dirs]

            for filename in filenames:
                if filename in self.ignore_files:
                    continue

                full_path = os.path.join(dirpath, filename)

                try:
                    file_hash = compute_file_hash(full_path)
                    meta = get_file_metadata(full_path)

                    record = FileRecord(
                        path=full_path,
                        hash=file_hash,
                        modified_time=meta["modified"],
                        size=meta["size"]
                    )

                    ht.set(full_path, record)

                except (OSError, IOError, PermissionError):
                    continue

        return ht
