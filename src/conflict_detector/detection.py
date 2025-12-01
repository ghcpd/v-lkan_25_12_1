from typing import List, Dict, Tuple
from collections import Counter


def aggregated_label(annotation: Dict[str, str]) -> str:
    """Turn an annotation dict into a combined label string: "intent=<x>|urgency=<y>"""
    intent = annotation.get("intent")
    urgency = annotation.get("urgency")
    return f"intent={intent}|urgency={urgency}"


def is_conflict(annotations: List[Dict[str, str]]) -> Tuple[bool, Dict]:
    """Return (is_conflict, stats)

    Conflict when not all labels are equal or if either intent or urgency differs.
    """
    if not annotations:
        return False, {"reason": "no_annotations", "count": 0}
    intents = [a.get("intent") for a in annotations]
    urgencies = [a.get("urgency") for a in annotations]
    intent_counter = Counter(intents)
    urgency_counter = Counter(urgencies)
    all_intents_same = len(intent_counter) == 1
    all_urgencies_same = len(urgency_counter) == 1
    is_conflict = not (all_intents_same and all_urgencies_same)
    stats = {
        "intent_counter": intent_counter,
        "urgency_counter": urgency_counter,
        "annotation_count": len(annotations),
    }
    return is_conflict, stats


def majority_combined_label(annotations: List[Dict[str, str]]):
    """Compute majority combined label (intent|urgency) and return counts.

    Returns dict: {"label":..., "count":..., "support":..., "counts": Counter}
    """
    labels = [aggregated_label(a) for a in annotations]
    from collections import Counter
    c = Counter(labels)
    label, count = c.most_common(1)[0]
    return {"label": label, "count": count, "support": count / len(labels), "counts": c}
