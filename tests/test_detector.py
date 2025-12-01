import json
from conflict_detector.detector import analyze_record, process_jsonl, suggest_final_label


def test_analyze_record_no_conflict():
    record = {
        "id": "1",
        "text": "Please invoice me for the last purchase.",
        "annotations": [
            {"annotator": "A1", "intent": "billing", "urgency": "low"},
            {"annotator": "A2", "intent": "billing", "urgency": "low"},
            {"annotator": "A3", "intent": "billing", "urgency": "low"},
        ],
    }
    res = analyze_record(record)
    assert res["is_conflict"] is False
    assert res["conflict_reason"] is None


def test_analyze_record_intent_conflict():
    record = {
        "id": "2",
        "text": "I can't log into my account and need help.",
        "annotations": [
            {"annotator": "A1", "intent": "account", "urgency": "medium"},
            {"annotator": "A2", "intent": "technical", "urgency": "medium"},
            {"annotator": "A3", "intent": "account", "urgency": "medium"},
        ],
    }
    res = analyze_record(record)
    assert res["is_conflict"] is True
    assert "intent disagreement" in res["conflict_reason"]
    # Suggested label should select a majority intent
    suggested = res["suggested_label"]
    assert "account" in suggested


def test_process_jsonl(tmp_path):
    data = [
        {
            "id": "1",
            "text": "Please invoice me for the last purchase.",
            "annotations": [
                {"annotator": "A1", "intent": "billing", "urgency": "low"},
                {"annotator": "A2", "intent": "billing", "urgency": "low"},
            ],
        },
        {
            "id": "2",
            "text": "This is urgent - my service is down.",
            "annotations": [
                {"annotator": "A1", "intent": "technical", "urgency": "high"},
                {"annotator": "A2", "intent": "technical", "urgency": "high"},
                {"annotator": "A3", "intent": "billing", "urgency": "medium"},
            ],
        },
    ]
    input_file = tmp_path / "sample.jsonl"
    output_file = tmp_path / "conflicts.jsonl"
    with open(input_file, "w", encoding="utf-8") as f:
        for r in data:
            json.dump(r, f)
            f.write("\n")

    report = process_jsonl(str(input_file), str(output_file), conflicts_only=True)
    assert report["total_conflicts"] == 1
    # Check output file contains the conflict record
    with open(output_file, "r", encoding="utf-8") as f:
        out = [json.loads(line) for line in f]
    assert len(out) == 1
    assert out[0]["id"] == "2"


def test_suggest_final_label_keyword_and_counts():
    record = {
        "id": "3",
        "text": "Please cancel my subscription right now.",
        "annotations": [
            {"annotator": "A1", "intent": "cancellation", "urgency": "high"},
            {"annotator": "A2", "intent": "billing", "urgency": "low"},
        ],
    }
    labeled, reasoning = suggest_final_label(record)
    assert "cancellation" in labeled
    # Keyword should support cancellation and urgency high
    assert reasoning["keyword_intent_hints"] and "cancellation" in reasoning["keyword_intent_hints"]
    assert reasoning["keyword_urgency_hints"] and "high" in reasoning["keyword_urgency_hints"]
