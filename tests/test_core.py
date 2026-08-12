import pytest

from trajscope.adapters import otel_spans_to_events
from trajscope.core import Event, attribute, critical_path, validate_trace


def test_failed_tool_ranks_first():
    xs = [
        Event("a", "reasoning", True, 10, 0.9),
        Event("b", "tool", False, 2000, 0.2, "a"),
        Event("c", "action", True, 20, 0.9, "b"),
    ]
    assert attribute(xs)[0].event_id == "b"
    assert critical_path(xs) == ["a", "b"]


def test_normalize_sums_to_one():
    from trajscope.core import normalize

    xs = [Event("a", "tool", False), Event("b", "action", True, parent="a")]
    assert abs(sum(x.score for x in normalize(attribute(xs))) - 1) < 1e-9


def test_compare_detects_regression():
    from trajscope.core import compare

    before = [Event("x", "tool", True, 20, 0.9)]
    after = [Event("x", "tool", False, 2000, 0.2)]
    assert compare(before, after)["x"] > 0


def test_rejects_duplicate_ids_and_cycles():
    with pytest.raises(ValueError, match="duplicate"):
        validate_trace([Event("x", "tool", True), Event("x", "action", True)])

    with pytest.raises(ValueError, match="cycle"):
        validate_trace(
            [
                Event("a", "tool", True, parent="b"),
                Event("b", "action", True, parent="a"),
            ]
        )


def test_otel_adapter_maps_status_parent_and_duration():
    events = otel_spans_to_events(
        [
            {
                "span_id": "a",
                "name": "reason",
                "start_time_unix_nano": 0,
                "end_time_unix_nano": 5_000_000,
            },
            {
                "span_id": "b",
                "parent_span_id": "a",
                "name": "tool.search",
                "status": {"code": "ERROR"},
                "duration_ms": 42,
                "attributes": {
                    "trajscope.kind": "tool",
                    "trajscope.confidence": 0.3,
                },
            },
        ]
    )
    assert events[1].parent == "a"
    assert events[1].success is False
    assert events[1].latency_ms == 42
    assert events[1].confidence == 0.3
