# Conflict Detector: v-lkan_25_12_1

This folder contains a small conflict-detection tool to analyze multi-annotator labels for disagreements.

Usage (local):

1. Create and activate a venv (Windows: cmd):

```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

2. Run the CLI:

```cmd
python -m conflict_detector.cli extract --input tickets_label.jsonl --output conflicts.jsonl
To export only conflict samples, add `--only-conflicts`:

```cmd
python -m conflict_detector.cli extract --input tickets_label.jsonl --output conflicts.jsonl --only-conflicts
```

You can also use `extract_conflicts.bat` and `run_tests.bat` to run extraction and tests using a specific Python interpreter (helpful if `python` is not on your PATH).
```

Outputs a JSONL file with conflict explanations and suggested labels.

NOTE: This repository's code and tests live in this subfolder; run commands from here.