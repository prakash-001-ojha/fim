import argparse
import time
from .core.file_scanner import FileScanner
from .core.database import BaselineStorage
from .core.reporter import IntegrityChecker
from .core.monitor import RealTimeMonitor


def main():
    parser = argparse.ArgumentParser(description="File Integrity Monitor")
    subparsers = parser.add_subparsers(dest="command")

    parser_init = subparsers.add_parser("init", help="Create baseline from directories")
    parser_init.add_argument("paths", nargs="+", help="Directories to scan")

    parser_check = subparsers.add_parser("check", help="Check integrity against baseline")
    parser_check.add_argument("paths", nargs="+", help="Directories to check")

    parser_monitor = subparsers.add_parser("monitor", help="Real-time monitor")
    parser_monitor.add_argument("paths", nargs="+", help="Directories to watch")

    args = parser.parse_args()

    storage = BaselineStorage()
    scanner = FileScanner()

    if args.command == "init":
        all_records = []

        for p in args.paths:
            print(f"Scanning {p}...")
            ht = scanner.scan_directory(p)
            all_records.extend([record for _, record in ht.items()])

        storage.save_to_json(all_records)
        storage.save_to_db(all_records)
        print(f"Baseline saved with {len(all_records)} files.")

    elif args.command == "check":
        baseline = storage.load_from_db()

        if not baseline:
            print("No baseline found. Run 'init' first.")
            return

        current_records = []

        for p in args.paths:
            print(f"Checking {p}...")
            ht = scanner.scan_directory(p)
            current_records.extend([record for _, record in ht.items()])

        changes = IntegrityChecker.compare(baseline, current_records)

        print(f"Added: {len(changes['added'])}")
        for item in changes["added"]:
            print(f"  + {item.path}")

        print(f"Modified: {len(changes['modified'])}")
        for old, new in changes["modified"]:
            print(f"  * {old.path}")

        print(f"Deleted: {len(changes['deleted'])}")
        for item in changes["deleted"]:
            print(f"  - {item.path}")

    elif args.command == "monitor":
        monitor = RealTimeMonitor(args.paths)
        print(f"Monitoring {args.paths}. Press Ctrl+C to stop.")

        try:
            monitor.start()
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            monitor.stop()
            print("Stopped.")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
