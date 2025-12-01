import json
import sys
from pathlib import Path
from src.conflict_detector import process_dataset, load_jsonl


def generate_markdown_report(conflicts, out_md: Path):
    total = len(conflicts)
    intents = {}
    urgencies = {}
    for c in conflicts:
        intents[c['suggested_label']['intent']] = intents.get(c['suggested_label']['intent'], 0) + 1
        urgencies[c['suggested_label']['urgency']] = urgencies.get(c['suggested_label']['urgency'], 0) + 1

    with out_md.open('w', encoding='utf-8') as f:
        f.write('# Conflict Detection Report\n\n')
        f.write(f'* Total conflicts: {total}\n')
        f.write('\n## Suggested intent summary\n')
        for k, v in sorted(intents.items(), key=lambda x: -x[1]):
            f.write(f'* {k}: {v}\n')
        f.write('\n## Suggested urgency summary\n')
        for k, v in sorted(urgencies.items(), key=lambda x: -x[1]):
            f.write(f'* {k}: {v}\n')


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: python tools/generate_report.py <input-jsonl> <out-dir>')
        sys.exit(1)
    inp = sys.argv[1]
    outdir = Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    out_json = outdir / 'conflicts.jsonl'
    out_md = outdir / 'conflicts_report.md'
    conflicts = process_dataset(inp, str(out_json), write_conflicts_only=True)
    generate_markdown_report(conflicts, out_md)
    print('Report generated at', out_md)
