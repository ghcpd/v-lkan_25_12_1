import json
import sys
import tempfile
from pathlib import Path
# add src folder to path so imports work in tests
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from conflict_detector.detection import is_conflict, majority_combined_label, aggregated_label
from conflict_detector.exporter import export_conflicts
from conflict_detector.models import Sample, Annotation


def make_sample(id, text, annos):
    return Sample(id=id, text=text, annotations=[Annotation(**a) for a in annos])


def test_is_conflict_true():
    annos = [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "request", "urgency": "high"},
    ]
    is_conf, stats = is_conflict(annos)
    assert is_conf
    assert stats["annotation_count"] == 2


def test_is_conflict_false_all_same():
    annos = [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "request", "urgency": "low"},
    ]
    is_conf, _ = is_conflict(annos)
    assert not is_conf


def test_majority_combined_label():
    annos = [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "request", "urgency": "low"},
        {"annotator": "A3", "intent": "bug", "urgency": "low"},
    ]
    maj = majority_combined_label(annos)
    assert maj["label"] == aggregated_label(annos[0])
    assert maj["count"] == 2


def test_exporter_writes_conflict_flags(tmp_path):
    samples = [
        make_sample("1", "I need help", [
            {"annotator": "A1", "intent": "request", "urgency": "low"},
            {"annotator": "A2", "intent": "request", "urgency": "low"},
        ]),
        make_sample("2", "There is a problem and a workaround", [
            {"annotator": "A1", "intent": "bug", "urgency": "high"},
            {"annotator": "A2", "intent": "request", "urgency": "low"},
        ]),
    ]
    out_file = tmp_path / "out.jsonl"
    export_conflicts(samples, str(out_file))
    lines = out_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 2
    entries = [json.loads(l) for l in lines]
    assert entries[0]["is_conflict"] is False
    assert entries[1]["is_conflict"] is True


def test_exporter_only_conflicts(tmp_path):
    samples = [
        make_sample("1", "I need help", [
            {"annotator": "A1", "intent": "request", "urgency": "low"},
            {"annotator": "A2", "intent": "request", "urgency": "low"},
        ]),
        make_sample("2", "There is a problem and a workaround", [
            {"annotator": "A1", "intent": "bug", "urgency": "high"},
            {"annotator": "A2", "intent": "request", "urgency": "low"},
        ]),
    ]
    out_file = tmp_path / "out.jsonl"
    export_conflicts(samples, str(out_file), only_conflicts=True)
    lines = out_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    e = json.loads(lines[0])
    assert e["id"] == "2"
