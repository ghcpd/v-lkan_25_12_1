"""
Conflict detection and resolution module for multi-annotator datasets.
Produces an output JSONL with per-sample conflict indication, reasoning, and suggested label.
"""

import json
from collections import Counter, defaultdict
from typing import Dict, List, Any

KEYWORD_INTENT_MAP = {
    'refund': 'billing_issue',
    'payment': 'billing_issue',
    'charged': 'billing_issue',
    'crash': 'bug_report',
    'crashes': 'bug_report',
    'error': 'bug_report',
    'won\'t open': 'bug_report',
    'login': 'account_issue',
    'password': 'account_issue',
    'verification': 'account_issue',
    'delete my account': 'account_issue',
    'cancel my subscription': 'subscription_issue',
    'subscription': 'subscription_issue',
    'promotions': 'general_inquiry',
    'return': 'general_inquiry',
}

KEYWORD_URGENCY_MAP = {
    'crash': 'critical',
    'crashes': 'critical',
    'cannot': 'high',
    'can\'t': 'high',
    'failed': 'high',
    'denied': 'medium',
    'please help': 'medium',
    'please': 'low',
    'how': 'low',
}


def load_jsonl(path: str) -> List[Dict[str, Any]]:
    samples = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            samples.append(json.loads(line))
    return samples


def has_conflict(sample: Dict[str, Any]) -> bool:
    annotations = sample.get('annotations', [])
    if not annotations:
        return False
    # Check both keys 'intent' and 'urgency'
    intents = {ann.get('intent') for ann in annotations if ann.get('intent') is not None}
    urgencies = {ann.get('urgency') for ann in annotations if ann.get('urgency') is not None}
    return len(intents) > 1 or len(urgencies) > 1


def get_majority_label(values: List[str]) -> str:
    if not values:
        return None
    count = Counter(values)
    most_common, freq = count.most_common(1)[0]
    # Check for tie
    tied = [v for v, f in count.items() if f == freq]
    if len(tied) > 1:
        return None  # tie
    return most_common


def extract_labels(sample: Dict[str, Any]) -> List[Dict[str, str]]:
    labels = []
    for ann in sample.get('annotations', []):
        labels.append({
            'annotator': ann.get('annotator'),
            'intent': ann.get('intent'),
            'urgency': ann.get('urgency')
        })
    return labels


def keyword_in_text(text: str, keyword: str) -> bool:
    return keyword.lower() in text.lower()


def suggest_label(sample: Dict[str, Any]) -> Dict[str, Any]:
    # Suggest both intent and urgency
    text = sample.get('text', '')
    annotations = sample.get('annotations', [])
    intent_vals = [ann.get('intent') for ann in annotations if ann.get('intent') is not None]
    urgency_vals = [ann.get('urgency') for ann in annotations if ann.get('urgency') is not None]

    suggested_intent = get_majority_label(intent_vals)
    suggested_urgency = get_majority_label(urgency_vals)

    reasons = []

    # For intents: if majority exists, use it but add confidence; if tie or None, use keyword heuristics
    if suggested_intent is not None:
        reasons.append(f"Intent majority='{suggested_intent}' with {Counter(intent_vals)[suggested_intent]}/{len(intent_vals)} votes")
    else:
        # Using keyword heuristics
        for kw, mapped in KEYWORD_INTENT_MAP.items():
            if keyword_in_text(text, kw):
                suggested_intent = mapped
                reasons.append(f"Intent mapped to '{mapped}' because found keyword '{kw}' in text")
                break
    if suggested_intent is None:
        suggested_intent = 'ambiguous'
        reasons.append("Intent ambiguous: no majority and no strong keywords")

    # For urgency
    if suggested_urgency is not None:
        reasons.append(f"Urgency majority='{suggested_urgency}' with {Counter(urgency_vals)[suggested_urgency]}/{len(urgency_vals)} votes")
    else:
        for kw, mapped in KEYWORD_URGENCY_MAP.items():
            if keyword_in_text(text, kw):
                suggested_urgency = mapped
                reasons.append(f"Urgency mapped to '{mapped}' because found keyword '{kw}' in text")
                break
    if suggested_urgency is None:
        suggested_urgency = 'unknown'
        reasons.append("Urgency ambiguous: no majority and no strong keywords")

    confidence = compute_confidence(intent_vals, urgency_vals, suggested_intent, suggested_urgency)

    return {
        'intent': suggested_intent,
        'urgency': suggested_urgency,
        'confidence': round(confidence, 2),
        'reasons': reasons
    }


def compute_confidence(intent_vals: List[str], urgency_vals: List[str], suggested_intent: str, suggested_urgency: str) -> float:
    # Simple heuristic: fraction of annotators agreeing on suggested labels, plus bonus if keyword matched
    total_ann = max(len(intent_vals), len(urgency_vals), 1)
    intent_agree = intent_vals.count(suggested_intent) if suggested_intent and suggested_intent != 'ambiguous' else 0
    urgency_agree = urgency_vals.count(suggested_urgency) if suggested_urgency and suggested_urgency != 'unknown' else 0
    # Weight intent and urgency equally; scale to 0..1
    base = (intent_agree + urgency_agree) / (2 * total_ann)
    # Increase if both have consensus >50%
    bonus = 0.2 if (intent_agree / total_ann >= 0.6 and urgency_agree / total_ann >= 0.6) else 0.0
    return min(1.0, base + bonus)


def analyze_conflict(sample: Dict[str, Any]) -> Dict[str, Any]:
    # Generates a structured explanation for why annotators disagreed
    text = sample.get('text', '')
    labels = extract_labels(sample)

    intents = [l['intent'] for l in labels]
    urgencies = [l['urgency'] for l in labels]

    intent_counts = Counter(intents)
    urgency_counts = Counter(urgencies)

    reasons = []

    if len(set(intents)) > 1:
        reasons.append(f"Different 'intent' labels found: {dict(intent_counts)}")
        # If text contains keywords pointing to different intents, note ambiguous wording
        present_mapped = set()
        for kw, mapped in KEYWORD_INTENT_MAP.items():
            if keyword_in_text(text, kw):
                present_mapped.add(mapped)
        if len(present_mapped) > 1:
            reasons.append("Text contains signals for multiple intents: " + ", ".join(present_mapped))
        if not present_mapped:
            reasons.append('Text ambiguous for intent; lacks strong intent keywords')

    if len(set(urgencies)) > 1:
        reasons.append(f"Different 'urgency' levels found: {dict(urgency_counts)}")
        if 'critical' in urgency_counts and 'low' in urgency_counts:
            reasons.append('Some annotators interpreted the issue as severe while others saw it as informational')

    # if none of the above, mark as inconsistent labels or possible guideline mismatch
    if not reasons:
        reasons.append('No obvious text cues; disagreement may be due to inconsistent annotation guidelines')

    return {
        'conflict_reason': '; '.join(reasons)
    }


def process_dataset(path_in: str, path_out: str, write_conflicts_only: bool = True) -> List[Dict[str, Any]]:
    samples = load_jsonl(path_in)
    results = []
    with open(path_out, 'w', encoding='utf-8') as fo:
        for s in samples:
            labels = extract_labels(s)
            conflict = has_conflict(s)
            ai = analyze_conflict(s) if conflict else {'conflict_reason': None}
            suggestion = suggest_label(s) if conflict else {
                'intent': get_majority_label([l['intent'] for l in labels]),
                'urgency': get_majority_label([l['urgency'] for l in labels]),
                'confidence': 1.0,
                'reasons': ['Full agreement among annotators']
            }

            out_obj = {
                'id': s.get('id'),
                'text': s.get('text'),
                'labels': labels,
                'is_conflict': conflict,
                'conflict_reason': ai.get('conflict_reason'),
                'suggested_label': {'intent': suggestion['intent'], 'urgency': suggestion['urgency']},
                'suggestion_confidence': suggestion['confidence'],
                'suggestion_reasons': suggestion['reasons']
            }
            if write_conflicts_only and not conflict:
                continue
            results.append(out_obj)
            fo.write(json.dumps(out_obj, ensure_ascii=False) + '\n')
    return results


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Detect conflicts in multi-annotator JSONL')
    parser.add_argument('--input', '-i', required=True, help='Input JSONL path')
    parser.add_argument('--output', '-o', required=True, help='Output JSONL path')
    args = parser.parse_args()
    process_dataset(args.input, args.output)
