from dataclasses import dataclass


@dataclass
class FileRecord:

    path: str
    hash: str
    modified_time: float
    size: int
