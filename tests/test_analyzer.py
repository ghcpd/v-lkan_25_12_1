import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from conflict_detector.analyzer import analyze_text_disagreement


def test_analyze_ambiguous_text():
    text = "I can't decide — should I upgrade or not?"
    reasons = analyze_text_disagreement(text)
    assert "ambiguous_text" in reasons


def test_analyze_multiple_aspects():
    text = "The system crashed, but the UI looks nice and all settings are saved, thanks."
    reasons = analyze_text_disagreement(text)
    assert "multiple_aspects" in reasons or "mixed_sentiment" in reasons or "ambiguous_text" in reasons
