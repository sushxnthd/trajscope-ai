import json
from pathlib import Path
from .core import Event

def load_trace(path: str | Path) -> list[Event]:
    raw = json.loads(Path(path).read_text())
    if not isinstance(raw, list):
        raise ValueError('trace must be a JSON array')
    return [Event(**row) for row in raw]
