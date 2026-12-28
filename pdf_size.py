"""Check PDF upload limits locally. Python 3.9+."""
import argparse
import csv
import re
import sys
from decimal import Decimal
from pathlib import Path


def parse_limit(value):
    match = re.fullmatch(r"(\d+(?:\.\d+)?)\s*(B|KB|MB|GB|KiB|MiB|GiB)?", value.strip(), re.I)
    if not match:
        raise argparse.ArgumentTypeError("Use a limit such as 200KB or 2MiB")
    unit = (match[2] or "B").upper()
    factor = 1024 if "I" in unit else 1000
    size = int(Decimal(match[1]) * factor ** "BKMG".index(unit[0]))
    if size < 1:
        raise argparse.ArgumentTypeError("Limit must be at least one byte")
    return size


def check(path, limit):
    with path.open("rb") as stream:
        if b"%PDF-" not in stream.read(1024):
            raise ValueError("PDF header missing")
    size = path.stat().st_size
    excess = max(0, size - limit)
    return ("OVER" if excess else "OK", size, excess, round(100 * excess / size, 2))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("limit", type=parse_limit)
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("-r", "--recursive", action="store_true")
    args = parser.parse_args(argv)
    writer = csv.writer(sys.stdout)
    writer.writerow(["path", "status", "bytes", "excess_bytes", "reduction_percent"])
    status, seen = 0, set()
    for item in args.paths:
        try:
            if item.is_dir():
                entries = item.rglob("*") if args.recursive else item.iterdir()
                paths = sorted(p for p in entries if p.suffix.lower() == ".pdf" and p.is_file())
            else:
                paths = [item]
            for path in paths:
                if path in seen:
                    continue
                seen.add(path)
                try:
                    row = check(path, args.limit)
                    writer.writerow(["./" + str(path) if str(path).startswith(("=", "+", "-", "@")) else str(path), *row])
                    if row[0] == "OVER":
                        status = max(status, 1)
                except (OSError, ValueError) as exc:
                    print(f"{path}: {exc}", file=sys.stderr)
                    status = 2
        except OSError as exc:
            print(exc, file=sys.stderr)
            status = 2
    if not seen:
        print("No PDFs found", file=sys.stderr)
        return 2
    return status


if __name__ == "__main__":
    sys.exit(main())
