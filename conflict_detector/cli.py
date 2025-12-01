import argparse
from conflict_detector.detector import process_jsonl


def main():
    parser = argparse.ArgumentParser(description="Detect and resolve annotator conflicts in JSONL dataset")
    parser.add_argument("--input", "-i", required=True, help="Input JSONL file")
    parser.add_argument("--output", "-o", required=True, help="Output JSONL file for conflicts")
    parser.add_argument("--all", action="store_true", help="Output all records (not only conflicts)")
    args = parser.parse_args()

    report = process_jsonl(args.input, args.output, conflicts_only=not args.all)
    print(f"Processed. Total conflicts: {report['total_conflicts']}")


if __name__ == "__main__":
    main()
