from __future__ import annotations
from dataclasses import dataclass
from math import exp
from typing import Iterable

@dataclass(frozen=True)
class Event:
    id: str
    kind: str
    success: bool
    latency_ms: float = 0.0
    confidence: float = 1.0
    parent: str | None = None

@dataclass(frozen=True)
class Attribution:
    event_id: str
    score: float
    direct_risk: float
    downstream_risk: float


def _risk(e: Event) -> float:
    failure = 1.0 if not e.success else 0.0
    slow = 1.0 - exp(-max(e.latency_ms, 0.0) / 1500.0)
    uncertainty = 1.0 - min(max(e.confidence, 0.0), 1.0)
    kind_weight = {'tool': 1.0, 'action': 0.9, 'observation': 0.55, 'reasoning': 0.4}.get(e.kind, 0.5)
    return kind_weight * (0.60 * failure + 0.22 * slow + 0.18 * uncertainty)


def attribute(events: Iterable[Event], decay: float = 0.62) -> list[Attribution]:
    seq = list(events)
    by_parent: dict[str, list[str]] = {}
    by_id = {e.id: e for e in seq}
    for e in seq:
        if e.parent and e.parent in by_id:
            by_parent.setdefault(e.parent, []).append(e.id)

    memo: dict[str, float] = {}
    def downstream(event_id: str) -> float:
        if event_id in memo:
            return memo[event_id]
        total = 0.0
        for child in by_parent.get(event_id, []):
            r = _risk(by_id[child])
            total += decay * (r + downstream(child))
        memo[event_id] = total
        return total

    out = []
    for e in seq:
        direct = _risk(e)
        child_risk = downstream(e.id)
        out.append(Attribution(e.id, direct + child_risk, direct, child_risk))
    return sorted(out, key=lambda x: x.score, reverse=True)


def critical_path(events: Iterable[Event]) -> list[str]:
    seq = list(events)
    scores = {a.event_id: a.score for a in attribute(seq)}
    by_id = {e.id: e for e in seq}
    if not scores:
        return []
    cur = max(scores, key=scores.get)
    path = [cur]
    while by_id[cur].parent in by_id:
        cur = by_id[cur].parent  # trace the suspect back to its origin
        path.append(cur)
    return list(reversed(path))


def normalize(attributions: list[Attribution]) -> list[Attribution]:
    total=sum(max(0,a.score) for a in attributions) or 1.0
    return [Attribution(a.event_id,a.score/total,a.direct_risk/total,a.downstream_risk/total) for a in attributions]

def compare(left: Iterable[Event], right: Iterable[Event]) -> dict[str,float]:
    l={a.event_id:a.score for a in attribute(left)}; r={a.event_id:a.score for a in attribute(right)}
    ids=l.keys()|r.keys()
    return {k:r.get(k,0.0)-l.get(k,0.0) for k in sorted(ids)}
