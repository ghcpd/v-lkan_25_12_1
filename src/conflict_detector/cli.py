import argparse
from .utils import load_jsonl
from .exporter import export_conflicts


def build_parser():
    p = argparse.ArgumentParser(prog="conflict_detector")
    sub = p.add_subparsers(dest="cmd")
    extract = sub.add_parser("extract", help="Extract conflicts from JSONL")
    extract.add_argument("--input", required=True)
    extract.add_argument("--output", required=True)
    extract.add_argument("--only-conflicts", action="store_true", help="Output only conflict samples to output file")
    return p


def main(argv=None):
    import sys
    p = build_parser()
    args = p.parse_args(argv)
    if args.cmd == "extract":
        samples = list(load_jsonl(args.input))
        export_conflicts(samples, args.output, only_conflicts=args.only_conflicts)
    else:
        p.print_help()

if __name__ == "__main__":
    main()
