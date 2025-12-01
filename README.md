# v-lkan_25_12_1

This repository contains a multi-annotator ticket dataset and a conflict detection/resolution tool.

## Structure
- `tickets_label.jsonl`: input dataset with annotations from multiple annotators
- `src/`: conflict detection module and CLI
- `tests/`: automated tests using pytest
- `docs/`: templates and documentation

## Usage
To run the conflict detection script (produces a JSONL with conflict entries):

Windows (cmd.exe):
python -m src.conflict_detector -i tickets_label.jsonl -o conflicts.jsonl

To process the whole dataset and write a full output, run with `write_conflicts_only=False` inside Python or use the CLI and edit the script.

## Running tests
1. Set up a virtual environment and install requirements:
	setup.sh
2. Run pytest:
	pytest -q

## Reproducibility
- `requirements.txt` — minimal pinned dependencies
- `Dockerfile` — for containerized runs
- `setup.sh` — for quick Windows environment setup

## Output format
Each output entry (JSON) contains:
```
{
  "id": "TICK-XXXX",
  "text": "...",
  "labels": [{"annotator": "ann_01", "intent": "...", "urgency": "..."}, ...],
  "is_conflict": true/false,
  "conflict_reason": "...",
  "suggested_label": {"intent": "...", "urgency": "..."},
  "suggestion_confidence": 0..1,
  "suggestion_reasons": ["...", "..."]
}
```
