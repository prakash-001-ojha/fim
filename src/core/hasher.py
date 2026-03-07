import hashlib
import os


def compute_file_hash(filepath, buffer_size=65536):

    sha256 = hashlib.sha256()

    with open(filepath, "rb") as f:

        while True:

            data = f.read(buffer_size)

            if not data:
                break

            sha256.update(data)

    return sha256.hexdigest()


def get_file_metadata(filepath):

    stat = os.stat(filepath)

    return {
        "modified": stat.st_mtime,
        "size": stat.st_size
    }
