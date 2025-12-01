import json
from typing import Iterable
from .models import Sample


def load_jsonl(path: str) -> Iterable[Sample]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            yield Sample(**obj)


def write_jsonl(path: str, iterable):
    import json
    with open(path, "w", encoding="utf-8") as f:
        for item in iterable:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")
