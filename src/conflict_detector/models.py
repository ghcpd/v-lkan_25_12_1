from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class Annotation(BaseModel):
    annotator: str
    intent: Optional[str]
    urgency: Optional[str]


class Sample(BaseModel):
    id: str
    text: str
    annotations: List[Annotation]


class ConflictOutput(BaseModel):
    id: str
    text: str
    labels: List[Dict[str, str]]
    is_conflict: bool
    conflict_reason: Optional[str] = None
    suggested_label: Optional[str] = None
    suggestion_details: Optional[Dict[str, Any]] = None
