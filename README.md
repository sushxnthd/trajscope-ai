# trajscope-ai

[![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF)](.github/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](pyproject.toml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[Live demo](https://sushxnthd.github.io/trajscope-ai/) | [Architecture](docs/architecture.md) | [Benchmarks](benchmarks/results.json)

Counterfactual-style attribution for agent traces. `trajscope` ranks the events most likely to explain a failed run and extracts the suspect path through the execution graph.

```bash
pip install -e .
trajscope examples/trace.json
```

## What it measures

Each event contributes direct risk from failure, latency and uncertainty. Risk is propagated through parent-child execution edges, so an early bad tool call can outrank harmless downstream symptoms.

```text
reasoning -> tool -> observation -> action
              ^              |
              +--------------+
              propagated risk
```

## Trace validation

`validate_trace` rejects duplicate event IDs and parent cycles before scoring. Missing parents remain allowed by default because partial exports are common, but strict validation is available with `allow_orphans=False`.

```python
from trajscope.core import validate_trace

validate_trace(events, allow_orphans=False)
```

## OpenTelemetry-style spans

The adapter accepts plain span mappings, so it does not require the OpenTelemetry SDK at runtime. It understands common span ID, parent ID, status and nanosecond timing fields, plus optional `trajscope.kind` and `trajscope.confidence` attributes.

```python
from trajscope.adapters import otel_spans_to_events
from trajscope.core import attribute

events = otel_spans_to_events(exported_spans)
report = attribute(events)
```

## Benchmark

`python benchmarks/run.py` generates 300 synthetic traces with one injected culprit and reports top-1 culprit recovery. The checked-in result is produced by that script.

## Scope

This is an attribution engine, not a causal-identification theorem. Scores are useful for triage and trace comparison. They should not be read as proof that an event caused a production failure.

## Roadmap

- native OpenTelemetry SDK hooks
- replay-backed counterfactual scoring
- HTML trace export

MIT licensed.
