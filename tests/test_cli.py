import json
import tempfile
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from conflict_detector.cli import main


def test_cli_extract(tmp_path, monkeypatch):
    sample1 = {"id": "x1", "text": "Please help, this is urgent", "annotations": [
        {"annotator": "A1", "intent": "request", "urgency": "high"},
        {"annotator": "A2", "intent": "request", "urgency": "high"},
        {"annotator": "A3", "intent": "bug", "urgency": "high"},
    ]}
    sample2 = {"id": "x2", "text": "Please help", "annotations": [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "request", "urgency": "low"},
    ]}
    infile = tmp_path / "in.jsonl"
    outfile = tmp_path / "out.jsonl"
    infile.write_text(json.dumps(sample1, ensure_ascii=False) + '\n' + json.dumps(sample2, ensure_ascii=False) + '\n', encoding='utf-8')
    # call CLI and request only conflicts
    main(["extract", "--input", str(infile), "--output", str(outfile), "--only-conflicts"]) 
    lines = outfile.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    obj = json.loads(lines[0])
    assert obj["id"] == "x1"
    assert obj["is_conflict"] is True
    assert "suggested_label" in obj
