import json
from pathlib import Path

import pytest

from label_conflict.data_io import load_tickets
from label_conflict.conflict_detector import ConflictDetector
from label_conflict.models import Ticket, Annotation


FIXTURE_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = FIXTURE_DIR / "tickets_label.jsonl"


@pytest.fixture(scope="module")
def detector():
    return ConflictDetector()


def test_no_conflict_all_agree(detector):
    ticket = Ticket(
        id="T0",
        text="All annotators agree.",
        annotations=[
            Annotation(annotator="a1", intent="billing_issue", urgency="high"),
            Annotation(annotator="a2", intent="billing_issue", urgency="high"),
            Annotation(annotator="a3", intent="billing_issue", urgency="high"),
        ],
    )
    processed = detector.process_ticket(ticket)
    assert processed.is_conflict is False
    assert processed.conflict_reason is None
    assert processed.suggested_label == "billing_issue|high"
    assert processed.majority_label == "billing_issue|high"


def test_conflict_detected_intent_difference(detector):
    ticket = Ticket(
        id="T1",
        text="I want a refund but the app says payment failed.",
        annotations=[
            Annotation(annotator="a1", intent="billing_issue", urgency="high"),
            Annotation(annotator="a2", intent="bug_report", urgency="medium"),
            Annotation(annotator="a3", intent="billing_issue", urgency="high"),
        ],
    )
    processed = detector.process_ticket(ticket)
    assert processed.is_conflict is True
    assert "multi-aspect" in processed.conflict_reason.lower()
    assert processed.suggested_label == "billing_issue|high"


def test_override_majority_with_high_urgency_bug(detector):
    ticket = Ticket(
        id="T2",
        text="App crashes during checkout and payment fails.",
        annotations=[
            Annotation(annotator="a1", intent="billing_issue", urgency="medium"),
            Annotation(annotator="a2", intent="billing_issue", urgency="medium"),
            Annotation(annotator="a3", intent="bug_report", urgency="critical"),
        ],
    )
    processed = detector.process_ticket(ticket)
    assert processed.is_conflict is True
    # minority bug_report|critical should override due to crash/payment cues and higher urgency
    assert processed.suggested_label == "bug_report|critical"
    assert "technical failure" in processed.suggestion_explanation.lower()


def test_no_majority_pick_highest_urgency_then_priority(detector):
    ticket = Ticket(
        id="T3",
        text="Multiple issues.",
        annotations=[
            Annotation(annotator="a1", intent="account_issue", urgency="low"),
            Annotation(annotator="a2", intent="billing_issue", urgency="medium"),
            Annotation(annotator="a3", intent="bug_report", urgency="high"),
        ],
    )
    processed = detector.process_ticket(ticket)
    assert processed.majority_label is None
    assert processed.suggested_label == "bug_report|high"  # highest urgency wins


def test_batch_conflict_count(detector):
    tickets = load_tickets(str(DATA_PATH))
    processed = detector.process(tickets)
    conflicts = [p for p in processed if p.is_conflict]
    conflict_ids = {p.id for p in conflicts}
    expected_conflicts = {
        "TICK-0026",
        "TICK-0027",
        "TICK-0028",
        "TICK-0046",
        "TICK-0047",
        "TICK-0048",
        "TICK-0049",
    }
    assert conflict_ids == expected_conflicts
    assert len(conflicts) == len(expected_conflicts)

