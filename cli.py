"""Command-line entry point for medical PNG redaction."""

import argparse
from pathlib import Path
import sys

from redactor import PngRedactor


def main():
    parser = argparse.ArgumentParser(description="Redact or inspect text in a single PNG.")
    legacy = len(sys.argv) > 1 and sys.argv[1] not in ("redact", "scan", "-h", "--help")
    if legacy:
        parser.add_argument("input", type=Path)
        parser.add_argument("output", type=Path)
        parser.add_argument("--selective", action="store_true")
    else:
        parser.add_argument("command", choices=("redact", "scan"),
                            help="Black out likely PHI or draw debug outlines.")
        parser.add_argument("input", type=Path)
        parser.add_argument("-o", "--output", type=Path, help="New output PNG path.")
    parser.add_argument("--box", type=int, nargs=4, action="append", default=[],
                        metavar=("LEFT", "TOP", "RIGHT", "BOTTOM"),
                        help="Always cover this rectangle. Repeat for additional regions.")
    args = parser.parse_args()
    if args.output is None:
        suffix = "redacted" if args.command == "redact" else "scan"
        args.output = args.input.with_name(f"{args.input.stem}-{suffix}.png")
    if args.output.suffix.lower() != ".png":
        parser.error("Choose an output filename ending in .png.")
    try:
        if args.output.exists():
            raise FileExistsError("Choose a new output path. The destination already exists.")
        engine = PngRedactor()
        data = args.input.read_bytes()
        regions = tuple(map(tuple, args.box))
        if legacy:
            output = engine.redact(data, selective=args.selective, regions=regions)
        elif args.command == "scan":
            output = engine.scan(data, regions=regions)
        else:
            output = engine.redact_phi(data, regions=regions)
        with args.output.open("xb") as handle:
            try:
                handle.write(output)
            except OSError:
                handle.close()
                args.output.unlink()
                raise
    except (OSError, ValueError, SyntaxError) as error:
        parser.exit(1, f"Redaction failed: {error}\n")
    print(f"Saved {args.output}")
    if not legacy and args.command == "scan":
        print("Debug preview contains the original identifiers.")
    else:
        print("Review the output for missed identifiers before sharing.")


if __name__ == "__main__":
    main()
