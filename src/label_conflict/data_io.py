import json
from typing import Iterable, List
from .models import Annotation, Ticket


def read_jsonl(path: str) -> Iterable[dict]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def load_tickets(path: str) -> List[Ticket]:
    tickets: List[Ticket] = []
    for obj in read_jsonl(path):
        annotations = [Annotation(
            annotator=a["annotator"],
            intent=a.get("intent"),
            urgency=a.get("urgency"),
        ) for a in obj.get("annotations", [])]
        tickets.append(Ticket(id=obj["id"], text=obj["text"], annotations=annotations))
    return tickets


def write_jsonl(path: str, records: Iterable[dict]):
    with open(path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
