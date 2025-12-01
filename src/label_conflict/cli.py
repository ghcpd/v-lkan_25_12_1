import argparse
import json
from pathlib import Path
from typing import Optional

from .data_io import load_tickets, write_jsonl
from .conflict_detector import ConflictDetector


def run(input_path: str, output_path: Optional[str] = None) -> int:
    tickets = load_tickets(input_path)
    detector = ConflictDetector()
    processed = detector.process(tickets)

    records = [
        {
            "id": p.id,
            "text": p.text,
            "labels": p.labels,
            "is_conflict": p.is_conflict,
            "conflict_reason": p.conflict_reason,
            "suggested_label": p.suggested_label,
            "majority_label": p.majority_label,
            "suggestion_confidence": p.suggestion_confidence,
            "suggestion_explanation": p.suggestion_explanation,
        }
        for p in processed
    ]

    if output_path:
        write_jsonl(output_path, records)
    else:
        # print to stdout
        for rec in records:
            print(json.dumps(rec, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser(description="Detect label conflicts and suggest resolutions.")
    parser.add_argument("input", help="Path to input JSONL with tickets")
    parser.add_argument("--output", "-o", help="Path to output JSONL (default: stdout)")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    run(str(input_path), args.output)


if __name__ == "__main__":
    main()
