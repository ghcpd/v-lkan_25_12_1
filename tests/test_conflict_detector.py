import os
import json
from src import conflict_detector as cd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_PATH = os.path.join(BASE_DIR, 'tickets_label.jsonl')


def test_has_conflict_examples():
    samples = cd.load_jsonl(DATA_PATH)
    # check some known IDs
    lookup = {s['id']: s for s in samples}
    assert cd.has_conflict(lookup['TICK-0026'])
    assert cd.has_conflict(lookup['TICK-0027'])
    assert cd.has_conflict(lookup['TICK-0028'])
    assert cd.has_conflict(lookup['TICK-0046'])
    assert cd.has_conflict(lookup['TICK-0047'])
    assert cd.has_conflict(lookup['TICK-0048'])
    assert cd.has_conflict(lookup['TICK-0049'])
    # check agreement sample
    assert not cd.has_conflict(lookup['TICK-0001'])


def test_suggest_label_consistency():
    samples = cd.load_jsonl(DATA_PATH)
    lookup = {s['id']: s for s in samples}
    sample = lookup['TICK-0026']
    suggestion = cd.suggest_label(sample)
    # majority intent should be billing_issue, urgency high
    assert suggestion['intent'] == 'billing_issue'
    assert suggestion['urgency'] == 'high'
    assert 0.0 <= suggestion['confidence'] <= 1.0

    # Check another conflicting sample
    sample2 = lookup['TICK-0027']
    suggestion2 = cd.suggest_label(sample2)
    assert suggestion2['intent'] == 'bug_report'
    assert suggestion2['urgency'] == 'critical'
    assert 0.0 <= suggestion2['confidence'] <= 1.0

    # Check TICK-0048
    sample3 = lookup['TICK-0048']
    suggestion3 = cd.suggest_label(sample3)
    assert suggestion3['intent'] == 'account_issue'
    assert suggestion3['urgency'] == 'high'


def test_process_dataset_conflicts_output(tmp_path):
    out = tmp_path / 'out.jsonl'
    results = cd.process_dataset(DATA_PATH, str(out), write_conflicts_only=True)
    ids = {r['id'] for r in results}
    # Known conflicting IDs should be present
    known_conflicts = {'TICK-0026','TICK-0027','TICK-0028','TICK-0046','TICK-0047','TICK-0048','TICK-0049'}
    assert known_conflicts.issubset(ids)
    # Ensure output entries have required fields
    for r in results:
        assert 'id' in r and 'text' in r and 'labels' in r
        assert 'is_conflict' in r and r['is_conflict'] is True
        assert 'suggested_label' in r and isinstance(r['suggested_label'], dict)


def test_analyze_conflict_reason():
    samples = cd.load_jsonl(DATA_PATH)
    lookup = {s['id']: s for s in samples}
    sample = lookup['TICK-0027']
    analysis = cd.analyze_conflict(sample)
    assert 'Different' in analysis['conflict_reason'] or 'ambiguous' in analysis['conflict_reason'].lower()
