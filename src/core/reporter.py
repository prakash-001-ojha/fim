from ..data_structures.hash_table import HashTable


class IntegrityChecker:
    @staticmethod
    def compare(baseline_records, current_records):
        baseline_dict = HashTable()
        current_dict = HashTable()

        for rec in baseline_records:
            baseline_dict.set(rec.path, rec)

        for rec in current_records:
            current_dict.set(rec.path, rec)

        added = []
        modified = []
        deleted = []

        for path, current in current_dict.items():
            baseline = baseline_dict.get(path)

            if baseline is None:
                added.append(current)
            elif (
                baseline.hash != current.hash or
                baseline.modified_time != current.modified_time or
                baseline.size != current.size
            ):
                modified.append((baseline, current))

        for path, baseline in baseline_dict.items():
            if current_dict.get(path) is None:
                deleted.append(baseline)

        return {
            "added": added,
            "modified": modified,
            "deleted": deleted
        }
