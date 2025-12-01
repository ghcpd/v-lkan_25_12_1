import argparse
import csv
import json
from pathlib import Path
from typing import Iterable, List


def read_jsonl(path: str) -> Iterable[dict]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def render_markdown(records: List[dict]) -> str:
    lines = []
    lines.append("# Conflict Report\n")
    total = len(records)
    conflicts = sum(1 for r in records if r.get("is_conflict"))
    lines.append(f"- Total samples: **{total}**\n")
    lines.append(f"- Conflicts: **{conflicts}**\n")
    lines.append("\n| ID | Conflict | Suggested | Majority | Confidence | Reason |\n")
    lines.append("| --- | --- | --- | --- | --- | --- |\n")
    for r in records:
        lines.append(
            f"| {r['id']} | {r['is_conflict']} | {r.get('suggested_label','')} | "
            f"{r.get('majority_label','')} | {r.get('suggestion_confidence','')} | "
            f"{(r.get('conflict_reason') or '').replace('|','/')} |"
        )
    return "\n".join(lines)


def render_csv(records: List[dict]) -> str:
    output = []
    fieldnames = [
        "id",
        "is_conflict",
        "suggested_label",
        "majority_label",
        "suggestion_confidence",
        "conflict_reason",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    # csv.DictWriter expects a file-like, so we'll emulate minimal interface
    class _ListWriter(list):
        def write(self, s):
            self.append(s)
    output = _ListWriter()
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for r in records:
        writer.writerow({k: r.get(k, "") for k in fieldnames})
    return "".join(output)


def render_json(records: List[dict]) -> str:
    return json.dumps(records, ensure_ascii=False, indent=2)


def main():
    parser = argparse.ArgumentParser(description="Generate a conflict report template from processed JSONL output.")
    parser.add_argument("input", help="Path to processed JSONL (output of label_conflict.cli)")
    parser.add_argument("--format", choices=["markdown", "csv", "json"], default="markdown")
    args = parser.parse_args()
    records = list(read_jsonl(args.input))
    if args.format == "markdown":
        print(render_markdown(records))
    elif args.format == "csv":
        print(render_csv(records))
    else:
        print(render_json(records))


if __name__ == "__main__":
    main()
