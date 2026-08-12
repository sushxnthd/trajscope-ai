from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import Any

from .core import Event


def _lookup(span: Mapping[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in span:
            return span[key]
    return default


def _status_ok(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, Mapping):
        value = value.get("code") or value.get("status_code")
    text = str(value).upper()
    return text not in {"ERROR", "STATUS_CODE_ERROR", "2"}


def _duration_ms(span: Mapping[str, Any]) -> float:
    direct = _lookup(span, "duration_ms", "latency_ms")
    if direct is not None:
        return max(0.0, float(direct))

    duration_ns = _lookup(span, "duration_ns")
    if duration_ns is not None:
        return max(0.0, float(duration_ns) / 1_000_000.0)

    start = _lookup(span, "start_time_unix_nano", "start_ns")
    end = _lookup(span, "end_time_unix_nano", "end_ns")
    if start is not None and end is not None:
        return max(0.0, (float(end) - float(start)) / 1_000_000.0)

    return 0.0


def otel_spans_to_events(spans: Iterable[Mapping[str, Any]]) -> list[Event]:
    events: list[Event] = []
    for span in spans:
        attributes = span.get("attributes") or {}
        if not isinstance(attributes, Mapping):
            attributes = {}

        event_id = _lookup(span, "span_id", "spanId", "id")
        if event_id is None:
            raise ValueError("span is missing span_id")

        parent = _lookup(span, "parent_span_id", "parentSpanId")
        kind = attributes.get("trajscope.kind") or attributes.get("gen_ai.operation.name")
        if not kind:
            name = str(span.get("name", "")).lower()
            kind = "tool" if "tool" in name else "action" if "action" in name else "reasoning"

        confidence = attributes.get("trajscope.confidence", 1.0)
        status = _lookup(span, "status", "status_code")

        events.append(
            Event(
                id=str(event_id),
                kind=str(kind),
                success=_status_ok(status),
                latency_ms=_duration_ms(span),
                confidence=float(confidence),
                parent=str(parent) if parent else None,
            )
        )
    return events
