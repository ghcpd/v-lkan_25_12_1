from typing import Iterable, List, Dict
from .models import ConflictOutput
from .detection import aggregated_label, is_conflict
from .suggestion import suggest_label
from .analyzer import analyze_disagreement


def export_conflicts(samples: Iterable, out_path: str, only_conflicts: bool = False):
    import json
    with open(out_path, "w", encoding="utf-8") as f:
        for s in samples:
            annotations = [a.dict() for a in s.annotations]
            labels = [{"annotator": a.annotator, "label": aggregated_label(a.dict())} for a in s.annotations]
            conflict_flag, stats = is_conflict(annotations)
            conflict_reason = None
            suggestion_obj = None
            if conflict_flag:
                details = analyze_disagreement(annotations, s.text)
                conflict_reason = ",".join(details.get("reasons", [])) or None
                suggestion_obj = suggest_label(annotations, s.text)
            output = ConflictOutput(
                id=s.id,
                text=s.text,
                labels=labels,
                is_conflict=conflict_flag,
                conflict_reason=conflict_reason,
                suggested_label=suggestion_obj.get("suggested_label") if suggestion_obj else None,
                suggestion_details=suggestion_obj,
            )
            if not only_conflicts or (only_conflicts and output.is_conflict):
                f.write(json.dumps(output.dict(), ensure_ascii=False) + "\n")
