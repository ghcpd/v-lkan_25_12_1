# Label Conflict Detector

This project detects annotation conflicts in `tickets_label.jsonl`, explains likely disagreement causes, and suggests resolved labels with reasoning.

## 🗂️ Repository layout
- `tickets_label.jsonl` — sample dataset
- `src/label_conflict` — library code
- `scripts/generate_report_template.py` — reporting helper
- `tests/` — pytest suite
- `requirements.txt`, `setup.sh`, `Dockerfile` — reproducible environment

## 🚀 Usage
### Local (Python ≥3.9)
```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python -m label_conflict.cli tickets_label.jsonl --output conflicts.jsonl
```

### Docker
```bash
docker build -t label-conflict .
docker run --rm -v "$PWD":/app label-conflict python -m label_conflict.cli tickets_label.jsonl --output conflicts.jsonl
```

### Output format
Each record:
```json
{
	"id": "...",
	"text": "...",
	"labels": [{"annotator": "A1", "label": "intent|urgency", "intent": "...", "urgency": "..."}, ...],
	"is_conflict": true,
	"conflict_reason": "...",
	"suggested_label": "intent|urgency",
	"majority_label": "intent|urgency" | null,
	"suggestion_confidence": "high|medium|low",
	"suggestion_explanation": "..."
}
```

## 🧪 Tests
```bash
pytest
```

## 📝 Reporting
Generate a simple Markdown/CSV report from the output:
```bash
python scripts/generate_report_template.py conflicts.jsonl --format markdown > report.md
python scripts/generate_report_template.py conflicts.jsonl --format csv > report.csv
```
