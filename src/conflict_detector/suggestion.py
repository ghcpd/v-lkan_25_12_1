from typing import List, Dict, Any
from .detection import aggregated_label, majority_combined_label
from .analyzer import analyze_disagreement


def suggest_label(annotations: List[Dict[str, str]], text: str) -> Dict[str, Any]:
    """Produce a suggested label with reasoning and confidence.

    Strategy:
    - If majority combined label exists (>0.5 support): suggest it with confidence depending on support.
    - If tie between top labels, check if intents agree or urgencies agree: prefer majority on an important dimension, else mark low confidence.
    - Lower confidence if text-level analysis indicates ambiguous or multiple aspects.
    """
    if not annotations:
        return {"suggested_label": None, "confidence": "low", "reason": "no_annotations"}

    maj = majority_combined_label(annotations)
    details = analyze_disagreement(annotations, text)
    support = maj["support"]
    suggested = maj["label"]
    confidence = "low"
    if support >= 0.8:
        confidence = "high"
    elif support >= 0.6:
        confidence = "medium"
    else:
        confidence = "low"

    # if analysis found ambiguous_text or multiple_aspects, degrade confidence
    if any(r in details.get("reasons", []) for r in ("ambiguous_text", "multiple_aspects")):
        if confidence == "high":
            confidence = "medium"
        elif confidence == "medium":
            confidence = "low"

    # tie-breaker heuristics: if intents are unanimous but urgency differs, favor intent-majority
    intents = [a.get("intent") for a in annotations]
    urgencies = [a.get("urgency") for a in annotations]
    from collections import Counter
    intent_counts = Counter(intents)
    urgency_counts = Counter(urgencies)
    if suggested and confidence == "low":
        # prefer unanimous intent if present
        if len(intent_counts) == 1 and len(urgency_counts) > 1:
            suggested = f"intent={intents[0]}|urgency={urgencies[0]}"
            confidence = "medium"

    explanation = (
        f"Majority label: {maj['label']} ({maj['count']}/{len(annotations)} annotators, support={maj['support']:.2f}). "
        f"Confidence={confidence}. Reasons: {', '.join(details.get('reasons', []) or ['none'])}."
    )

    return {
        "suggested_label": suggested,
        "confidence": confidence,
        "explanation": explanation,
        "majority_count": maj["count"],
        "support": maj["support"],
    }

