from dataclasses import dataclass
from typing import List, Dict, Optional


@dataclass
class Annotation:
    annotator: str
    intent: str
    urgency: str


@dataclass
class Ticket:
    id: str
    text: str
    annotations: List[Annotation]


@dataclass
class ProcessedSample:
    id: str
    text: str
    labels: List[Dict[str, str]]  # [{annotator, label, intent, urgency}]
    is_conflict: bool
    conflict_reason: Optional[str]
    suggested_label: str
    majority_label: Optional[str] = None
    suggestion_confidence: Optional[str] = None
    suggestion_explanation: Optional[str] = None
