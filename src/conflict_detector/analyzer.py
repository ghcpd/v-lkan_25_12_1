from collections import Counter
from typing import List, Dict, Any
import re

POSITIVE_WORDS = {"good", "great", "thanks", "thank", "please", "love", "liked", "helpful", "resolved"}
NEGATIVE_WORDS = {"bad", "problem", "issue", "fail", "error", "not", "can't", "cannot", "unable", "urgent"}


def analyze_text_disagreement(text: str) -> List[str]:
    """Simple heuristics to determine reasons for disagreement.

    Returns list of reasons found (strings e.g., 'ambiguous_text', 'mixed_sentiment').
    """
    reasons = []
    txt = text.lower()
    # ambiguous if contains question, multiple clauses joined by 'and', 'or' or 'but'
    if "?" in txt or re.search(r"\band\b|\bor\b|\bbut\b|/", txt):
        reasons.append("ambiguous_text")
    # mixed sentiment if both positive/negative words present
    pos = any(w in txt for w in POSITIVE_WORDS)
    neg = any(w in txt for w in NEGATIVE_WORDS)
    if pos and neg:
        reasons.append("mixed_sentiment")
    # multiple aspects: commas separate clauses longer than 12 chars each
    if "," in txt:
        clauses = [c.strip() for c in txt.split(",") if c.strip()]
        long_clauses = [c for c in clauses if len(c.split()) > 5]
        if len(long_clauses) > 1:
            reasons.append("multiple_aspects")
    return reasons


def analyze_disagreement(annotations: List[Dict[str, str]], text: str) -> Dict[str, Any]:
    """Return a dict with reasons and simple stats about disagreements.

    heuristics include annotation spread and text-level signals.
    """
    intents = [a.get("intent") for a in annotations]
    urgencies = [a.get("urgency") for a in annotations]
    intent_counts = Counter(intents)
    urgency_counts = Counter(urgencies)
    reasons = analyze_text_disagreement(text)
    # guideline issues if many unique labels relative to annotators
    unique_intents = len(intent_counts)
    unique_urgencies = len(urgency_counts)
    if unique_intents > 2 or unique_urgencies > 2:
        reasons.append("inconsistent_guidelines_or_annotator_behavior")
    # annotate minority vs majority sizes
    return {
        "reasons": reasons,
        "intent_counts": intent_counts,
        "urgency_counts": urgency_counts,
    }
