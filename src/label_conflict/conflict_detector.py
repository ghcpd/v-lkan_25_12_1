from collections import Counter
from typing import Dict, List, Optional, Tuple

from .models import Ticket, ProcessedSample


INTENT_PRIORITY = [
    "bug_report",
    "billing_issue",
    "subscription_issue",
    "account_issue",
    "general_inquiry",
]

URGENCY_ORDER = ["critical", "high", "medium", "low"]


class ConflictDetector:
    def __init__(self, intent_priority: Optional[List[str]] = None):
        # Higher priority earlier in list
        self.intent_priority = intent_priority or INTENT_PRIORITY
        self.intent_index = {label: i for i, label in enumerate(self.intent_priority)}

    def _labels_for_ticket(self, ticket: Ticket) -> List[Dict[str, str]]:
        # Combine intent & urgency into a single label string for conflict reporting
        return [
            {
                "annotator": ann.annotator,
                "label": f"{ann.intent}|{ann.urgency}",
                "intent": ann.intent,
                "urgency": ann.urgency,
            }
            for ann in ticket.annotations
        ]

    def _majority_vote(self, labels: List[str]) -> Tuple[Optional[str], Counter]:
        counter = Counter(labels)
        if not counter:
            return None, counter
        most_common = counter.most_common()
        # If tie, return None to force reasoning-based selection
        if len(most_common) > 1 and most_common[0][1] == most_common[1][1]:
            return None, counter
        return most_common[0][0], counter

    def _severity_score(self, urgency: str) -> int:
        try:
            return URGENCY_ORDER.index(urgency)
        except ValueError:
            return len(URGENCY_ORDER)

    def _resolve_label(self, ticket: Ticket, labels: List[Dict[str, str]], majority_label: Optional[str]) -> Tuple[str, str]:
        """
        Returns (suggested_label, explanation)
        Strategy:
        - If majority_label exists, prefer it unless counter-evidence: a higher-urgency minority intent strongly matches text cues.
        - If no majority: urgency severity wins; ties broken by intent priority.
        """
        # Helper: parse combined label
        def split(lbl: str) -> Tuple[str, str]:
            intent, urgency = lbl.split("|")
            return intent, urgency

        # If majority_label is available, evaluate potential override
        if majority_label:
            maj_intent, maj_urgency = split(majority_label)
            text_lower = ticket.text.lower()
            override_candidate = None
            override_reason = None
            for lbl in labels:
                if lbl["label"] == majority_label:
                    continue
                intent, urgency = lbl["intent"], lbl["urgency"]
                # override if urgency is higher severity and text cues favor this intent
                if self._severity_score(urgency) < self._severity_score(maj_urgency):
                    if intent == "bug_report" and any(k in text_lower for k in ["crash", "error", "bug", "fail", "won't open", "blank"]):
                        override_candidate = lbl["label"]
                        override_reason = "Minority label has higher urgency and matches technical failure cues."
                        break
                    if intent in {"billing_issue", "subscription_issue"} and any(k in text_lower for k in ["payment", "billing", "refund", "subscription", "auto-renew"]):
                        override_candidate = lbl["label"]
                        override_reason = "Minority label has higher urgency and matches financial/subscription cues."
                        break
            if override_candidate:
                return override_candidate, override_reason
            return majority_label, "Majority agreement among annotators."

        # No clear majority: use urgency severity then intent priority
        split_labels = [lbl["label"].split("|") for lbl in labels]
        # pick label with minimal urgency score (critical>high>medium>low)
        best_idx = min(range(len(split_labels)), key=lambda i: self._severity_score(split_labels[i][1]))
        chosen = labels[best_idx]["label"]
        explanation = "No majority; selected label with highest urgency."
        # If multiple labels share same urgency, choose one with higher intent priority
        best_urgency_score = self._severity_score(split_labels[best_idx][1])
        candidates = [i for i, su in enumerate(split_labels) if self._severity_score(su[1]) == best_urgency_score]
        if len(candidates) > 1:
            def priority(idx: int) -> int:
                intent = split_labels[idx][0]
                return self.intent_index.get(intent, len(self.intent_priority))
            best_idx = min(candidates, key=priority)
            chosen = labels[best_idx]["label"]
            explanation = "No majority; urgency tie broken by intent priority."
        return chosen, explanation

    def _conflict_reason(self, ticket: Ticket, labels: List[Dict[str, str]]) -> Optional[str]:
        distinct = {lbl["label"] for lbl in labels}
        if len(distinct) <= 1:
            return None
        # Analyze possible causes
        intents = {lbl["intent"] for lbl in labels}
        urgencies = {lbl["urgency"] for lbl in labels}
        reasons: List[str] = []
        if len(intents) > 1:
            reasons.append("Ambiguous or multi-aspect text touches multiple intents.")
        if len(urgencies) > 1:
            reasons.append("Annotators disagreed on severity.")
        # Heuristic textual cues for multi-aspect
        text_lower = ticket.text.lower()
        if (
            any(keyword in text_lower for keyword in ["crash", "error", "bug"])
            and any(keyword in text_lower for keyword in ["payment", "billing", "refund", "subscription"])
        ):
            reasons.append("Text mixes technical failure with financial/subscription context.")
        if not reasons:
            reasons.append("Possible guideline ambiguity or annotator subjectivity.")
        return " ".join(reasons)

    def process_ticket(self, ticket: Ticket) -> ProcessedSample:
        labels = self._labels_for_ticket(ticket)
        label_strings = [lbl["label"] for lbl in labels]
        majority_label, counter = self._majority_vote(label_strings)
        is_conflict = len(set(label_strings)) > 1
        conflict_reason = self._conflict_reason(ticket, labels) if is_conflict else None
        suggested_label, explanation = self._resolve_label(ticket, labels, majority_label)
        # Confidence heuristic: if majority exists -> high; else medium if urgency distinct; else low
        if majority_label:
            confidence = "high"
        elif len({lbl["urgency"] for lbl in labels}) > 1:
            confidence = "medium"
        else:
            confidence = "low"
        return ProcessedSample(
            id=ticket.id,
            text=ticket.text,
            labels=[
                {
                    "annotator": l["annotator"],
                    "label": l["label"],
                    "intent": l["intent"],
                    "urgency": l["urgency"],
                }
                for l in labels
            ],
            is_conflict=is_conflict,
            conflict_reason=conflict_reason,
            suggested_label=suggested_label,
            majority_label=majority_label,
            suggestion_confidence=confidence,
            suggestion_explanation=explanation,
        )

    def process(self, tickets: List[Ticket]) -> List[ProcessedSample]:
        return [self.process_ticket(t) for t in tickets]
