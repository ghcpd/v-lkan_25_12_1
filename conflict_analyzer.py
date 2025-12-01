"""
Label Conflict Analyzer - Core Module

This module provides functionality to:
1. Detect conflicts in multi-annotator labels
2. Analyze causes of disagreement
3. Suggest resolved labels with reasoning
"""

from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Tuple, Optional
from collections import Counter
import json


@dataclass
class Annotation:
    """Represents a single annotator's labels for a ticket."""
    annotator: str
    intent: str
    urgency: str

    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class TicketSample:
    """Represents a ticket with annotations from multiple annotators."""
    id: str
    text: str
    annotations: List[Annotation]

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TicketSample':
        annotations = [
            Annotation(
                annotator=ann['annotator'],
                intent=ann['intent'],
                urgency=ann['urgency']
            )
            for ann in data['annotations']
        ]
        return cls(
            id=data['id'],
            text=data['text'],
            annotations=annotations
        )


@dataclass
class ConflictAnalysis:
    """Represents the analysis result for a ticket."""
    id: str
    text: str
    labels: List[Dict[str, str]]
    is_conflict: bool
    conflict_reason: Optional[str]
    suggested_label: Dict[str, str]
    confidence_score: float
    reasoning: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'labels': self.labels,
            'is_conflict': self.is_conflict,
            'conflict_reason': self.conflict_reason,
            'suggested_label': self.suggested_label,
            'confidence_score': self.confidence_score,
            'reasoning': self.reasoning
        }


class ConflictDetector:
    """Detects and analyzes label conflicts among annotators."""

    def __init__(self):
        self.urgency_priority = {
            'critical': 4,
            'high': 3,
            'medium': 2,
            'low': 1
        }

    def detect_conflict(self, annotations: List[Annotation]) -> Tuple[bool, Optional[str]]:
        """
        Detect if there's a conflict in annotations.

        A conflict exists when:
        - Intent labels differ among annotators
        - Urgency levels differ among annotators

        Returns:
            Tuple[bool, str]: (is_conflict, conflict_description)
        """
        if not annotations or len(annotations) < 2:
            return False, None

        intents = [ann.intent for ann in annotations]
        urgencies = [ann.urgency for ann in annotations]

        intent_conflict = len(set(intents)) > 1
        urgency_conflict = len(set(urgencies)) > 1

        if not (intent_conflict or urgency_conflict):
            return False, None

        conflict_desc = []
        if intent_conflict:
            intent_counts = Counter(intents)
            conflict_desc.append(f"Intent disagreement: {dict(intent_counts)}")
        if urgency_conflict:
            urgency_counts = Counter(urgencies)
            conflict_desc.append(f"Urgency disagreement: {dict(urgency_counts)}")

        return True, "; ".join(conflict_desc)

    def analyze_conflict_cause(self, sample: TicketSample) -> str:
        """
        Analyze possible causes of disagreement.

        Examines text characteristics to infer why annotators might disagree.
        """
        text = sample.text.lower()
        causes = []

        # Check for ambiguous language indicators
        ambiguous_keywords = [
            'might', 'maybe', 'could', 'seems', 'possibly', 'somewhat',
            'partially', 'or', 'and/or'
        ]
        if any(keyword in text for keyword in ambiguous_keywords):
            causes.append("Text contains ambiguous language")

        # Check for multiple aspects
        aspect_keywords = {
            'bug': ['crash', 'error', 'broken', 'won\'t', 'doesn\'t work', 'fail'],
            'payment': ['payment', 'charge', 'refund', 'billing', 'bill'],
            'account': ['account', 'login', 'password', 'unlock', 'email'],
            'subscription': ['subscription', 'auto-renewal', 'activate']
        }

        found_aspects = []
        for aspect, keywords in aspect_keywords.items():
            if any(kw in text for kw in keywords):
                found_aspects.append(aspect)

        if len(found_aspects) > 1:
            causes.append(f"Text mentions multiple aspects: {', '.join(found_aspects)}")

        # Check for mixed sentiment or urgency indicators
        urgency_keywords = {
            'critical': ['immediately', 'urgent', 'critical', 'please help', 'asap'],
            'high': ['important', 'waiting', 'blocked'],
            'mixed': ['but', 'however', 'although', 'yet']
        }

        high_priority = any(kw in text for kw in urgency_keywords['critical'])
        low_priority = any(kw in text for kw in urgency_keywords['high'])
        mixed_sentiment = any(kw in text for kw in urgency_keywords['mixed'])

        if mixed_sentiment:
            causes.append("Text contains contrasting information (e.g., 'but', 'however')")

        # Check for incomplete information
        if len(text.split()) < 10:
            causes.append("Text is brief and lacks context")

        if not causes:
            causes.append("Possible inconsistent interpretation of guidelines")

        return "; ".join(causes)

    def suggest_resolved_label(
        self,
        sample: TicketSample,
        is_conflict: bool
    ) -> Tuple[Dict[str, str], float, str]:
        """
        Suggest a resolved label with confidence score and reasoning.

        Strategy:
        1. If no conflict, use unanimous label
        2. If conflict, use weighted voting considering:
           - Majority vote (primary)
           - Urgency escalation (higher urgency often prioritized in real systems)
           - Text context analysis
        """
        intents = [ann.intent for ann in sample.annotations]
        urgencies = [ann.urgency for ann in sample.annotations]

        intent_counter = Counter(intents)
        urgency_counter = Counter(urgencies)

        majority_intent = intent_counter.most_common(1)[0][0]
        majority_urgency = urgency_counter.most_common(1)[0][0]

        # Calculate confidence score
        if not is_conflict:
            confidence = 1.0
            reasoning = "All annotators agreed on the label."
        else:
            # Confidence based on agreement percentage for majority label
            intent_agreement = intent_counter[majority_intent] / len(intents)
            urgency_agreement = urgency_counter[majority_urgency] / len(urgencies)
            confidence = (intent_agreement + urgency_agreement) / 2

            reasoning_parts = [
                f"Majority intent: {majority_intent} ({intent_counter[majority_intent]}/{len(intents)} votes)",
                f"Majority urgency: {majority_urgency} ({urgency_counter[majority_urgency]}/{len(urgencies)} votes)"
            ]

            # Check for urgency escalation pattern
            urgency_levels = [self.urgency_priority.get(u, 0) for u in urgencies]
            if max(urgency_levels) - min(urgency_levels) > 1:
                reasoning_parts.append("Urgency escalation detected - some annotators marked higher priority")

            # Text-based heuristics
            text_lower = sample.text.lower()
            if any(word in text_lower for word in ['crash', 'critical', 'immediately', 'blocked']):
                reasoning_parts.append("Text keywords suggest higher urgency")

            reasoning = "; ".join(reasoning_parts)

        return {
            'intent': majority_intent,
            'urgency': majority_urgency
        }, confidence, reasoning

    def analyze(self, sample: TicketSample) -> ConflictAnalysis:
        """
        Perform complete conflict analysis for a ticket sample.

        Returns:
            ConflictAnalysis: Detailed analysis including conflict detection,
                            cause analysis, and suggested label
        """
        # Extract labels for output
        labels = [
            {
                'annotator': ann.annotator,
                'intent': ann.intent,
                'urgency': ann.urgency
            }
            for ann in sample.annotations
        ]

        # Detect conflict
        is_conflict, conflict_reason = self.detect_conflict(sample.annotations)

        # Analyze cause if conflict exists
        conflict_cause = None
        if is_conflict:
            conflict_cause = self.analyze_conflict_cause(sample)

        # Suggest resolved label
        suggested_label, confidence, reasoning = self.suggest_resolved_label(
            sample,
            is_conflict
        )

        return ConflictAnalysis(
            id=sample.id,
            text=sample.text,
            labels=labels,
            is_conflict=is_conflict,
            conflict_reason=conflict_cause if is_conflict else None,
            suggested_label=suggested_label,
            confidence_score=confidence,
            reasoning=reasoning
        )
