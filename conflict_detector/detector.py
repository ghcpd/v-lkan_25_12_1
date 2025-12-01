import json
import re
from collections import Counter, defaultdict
from typing import List, Dict, Any, Tuple, Optional


def normalize_label(annotation: Dict[str, Any]) -> str:
    # Represent label as 'intent||urgency' for compactness
    intent = annotation.get("intent") or ""
    urgency = annotation.get("urgency") or ""
    return f"{intent.strip().lower()}||{urgency.strip().lower()}"


def parse_annotations(record: Dict[str, Any]) -> List[Dict[str, str]]:
    # Each annotator label as dict
    ann = record.get("annotations") or []
    out = []
    for a in ann:
        annotator = a.get("annotator") or "unknown"
        intent = a.get("intent") or ""
        urgency = a.get("urgency") or ""
        out.append({"annotator": annotator, "intent": intent, "urgency": urgency})
    return out


def detect_conflict_annotations(annotations: List[Dict[str, str]]) -> Tuple[bool, Optional[str]]:
    # Conflict occurs if any of the fields differ among annotators
    intents = set(a.get("intent", "").strip().lower() for a in annotations)
    urgencies = set(a.get("urgency", "").strip().lower() for a in annotations)
    is_conflict = False
    reason_parts = []
    if len(intents - {""}) > 1:
        is_conflict = True
        reason_parts.append("intent disagreement")
    if len(urgencies - {""}) > 1:
        is_conflict = True
        reason_parts.append("urgency disagreement")
    if not is_conflict:
        return False, None
    return True, ", ".join(reason_parts)


def keyword_intent_hints(text: str) -> List[str]:
    # Simple keyword mapping to suggest intents based on text
    text_l = text.lower()
    mapping = {
        "billing": ["invoice", "billing", "charge", "refund", "payment", "paid"],
        "account": ["password", "login", "username", "account", "access"],
        "technical": ["error", "bug", "issue", "crash", "fail", "failure", "not working"],
        "feature": ["feature", "enhancement", "improve", "request", "suggestion"],
        "cancellation": ["cancel", "cancelled", "unsubscribe", "stop subscription"],
        "shipping": ["shipping", "delivery", "track", "tracking"],
    }
    hints = []
    for intent, keywords in mapping.items():
        for kw in keywords:
            if kw in text_l:
                hints.append(intent)
                break
    return hints


def keyword_urgency_hints(text: str) -> List[str]:
    text_l = text.lower()
    mapping = {
        "high": ["asap", "urgent", "immediately", "right now", "soon", "critical"],
        "medium": ["soonish", "shortly", "in a few days", "medium"],
        "low": ["whenever", "later", "low", "not urgent", "no rush"],
    }
    hints = []
    for urg, keywords in mapping.items():
        for kw in keywords:
            if kw in text_l:
                hints.append(urg)
                break
    return hints


def suggest_final_label(record: Dict[str, Any]) -> Tuple[str, Dict[str, Any]]:
    annotations = parse_annotations(record)
    text = record.get("text", "") or ""

    # Count intents and urgencies
    intent_counts = Counter(a["intent"].strip().lower() for a in annotations if a.get("intent"))
    urgency_counts = Counter(a["urgency"].strip().lower() for a in annotations if a.get("urgency"))

    best_intent, best_urgency = None, None
    reason_parts = []

    def majority_choice(counter: Counter) -> Optional[str]:
        if not counter:
            return None
        most, count = counter.most_common(1)[0]
        total = sum(counter.values())
        if count > total / 1.5:  # arbitrary threshold for strong majority (~66%)
            return most
        return most  # still return top choice but with lower confidence

    # Use keyword hints as tie-breakers or to strengthen confidence
    intent_hints = keyword_intent_hints(text)
    urgency_hints = keyword_urgency_hints(text)

    if intent_counts:
        best_intent = majority_choice(intent_counts)
        if best_intent in intent_hints:
            reason_parts.append(f"intent hint matches majority ({best_intent})")
        elif intent_hints and best_intent not in intent_hints:
            reason_parts.append(f"intent hint suggests {intent_hints[0]}, majority was {best_intent}")
    else:
        if intent_hints:
            best_intent = intent_hints[0]
            reason_parts.append(f"intent suggested by keywords: {best_intent}")

    if urgency_counts:
        best_urgency = majority_choice(urgency_counts)
        if best_urgency in urgency_hints:
            reason_parts.append(f"urgency hint matches majority ({best_urgency})")
        elif urgency_hints and best_urgency not in urgency_hints:
            reason_parts.append(f"urgency hint suggests {urgency_hints[0]}, majority was {best_urgency}")
    else:
        if urgency_hints:
            best_urgency = urgency_hints[0]
            reason_parts.append(f"urgency suggested by keywords: {best_urgency}")

    # Confidence reasoning
    def build_confidence(counter: Counter, chosen: Optional[str]) -> float:
        if not chosen or not counter:
            return 0.0
        total = sum(counter.values())
        return round(counter[chosen] / total, 3)

    intent_conf = build_confidence(intent_counts, best_intent)
    urg_conf = build_confidence(urgency_counts, best_urgency)

    # Additional rationale
    if not annotations:
        final_label = "unknown||unknown"
        reason_parts.append("no annotations")
    else:
        # If no majority or conflicting, prefer hint if stronger
        final_intent = best_intent or "unknown"
        final_urgency = best_urgency or "unknown"
        final_label = f"{final_intent}||{final_urgency}"

    reasoning = {
        "intent_confidence": intent_conf,
        "urgency_confidence": urg_conf,
        "intent_counts": dict(intent_counts),
        "urgency_counts": dict(urgency_counts),
        "keyword_intent_hints": intent_hints,
        "keyword_urgency_hints": urgency_hints,
        "decision_parts": reason_parts,
    }

    return final_label, reasoning


def analyze_record(record: Dict[str, Any]) -> Dict[str, Any]:
    record_id = record.get("id")
    text = record.get("text")
    annotations = parse_annotations(record)
    labels = []
    for a in annotations:
        labels.append({"annotator": a["annotator"], "label": f"{a['intent']}||{a['urgency']}"})

    is_conflict, conflict_reason = detect_conflict_annotations(annotations)
    suggested_label, reasoning = suggest_final_label(record)

    out = {
        "id": record_id,
        "text": text,
        "labels": labels,
        "is_conflict": is_conflict,
        "conflict_reason": conflict_reason,
        "suggested_label": suggested_label,
        "suggestion_reasoning": reasoning,
    }
    return out


def process_jsonl(input_path: str, output_path: str, conflicts_only: bool = True) -> Dict[str, Any]:
    processed = []
    with open(input_path, "r", encoding="utf-8") as inf:
        for line in inf:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            analyzed = analyze_record(r)
            if conflicts_only and not analyzed["is_conflict"]:
                continue
            processed.append(analyzed)
    # Save
    with open(output_path, "w", encoding="utf-8") as outf:
        for p in processed:
            json.dump(p, outf, ensure_ascii=False)
            outf.write("\n")
    report = {
        "input": input_path,
        "output": output_path,
        "total_conflicts": len(processed),
    }
    return report
