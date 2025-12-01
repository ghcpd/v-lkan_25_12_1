import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from conflict_detector.suggestion import suggest_label


def test_suggestion_majority_high_confidence():
    annos = [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "request", "urgency": "low"},
        {"annotator": "A3", "intent": "request", "urgency": "low"},
        {"annotator": "A4", "intent": "bug", "urgency": "low"},
    ]
    text = "Please help, this is not working"
    s = suggest_label(annos, text)
    assert s["confidence"] in ("high", "medium")
    assert s["suggested_label"].startswith("intent=request")


def test_suggestion_tie_low_confidence():
    annos = [
        {"annotator": "A1", "intent": "request", "urgency": "low"},
        {"annotator": "A2", "intent": "bug", "urgency": "low"},
    ]
    text = "I have this issue"
    s = suggest_label(annos, text)
    assert s["confidence"] == "low"
