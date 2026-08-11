# trajscope-ai

[![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF)](.github/workflows/ci.yml) [![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)](pyproject.toml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[**Live demo →**](https://sushxnthd.github.io/trajscope-ai/) · [Architecture](docs/architecture.md) · [Benchmarks](benchmarks/results.json)


Counterfactual-style attribution for agent traces. `trajscope` ranks the events most likely to explain a failed run and extracts the suspect path through the execution graph.

```bash
pip install -e .
trajscope examples/trace.json
```

## What it measures

Each event contributes direct risk from failure, latency and uncertainty. Risk is then propagated through parent/child execution edges, so an early bad tool call can outrank harmless downstream symptoms.

```text
reasoning -> tool -> observation -> action
              ^              |
              |-- propagated risk
```

## Benchmark

`python benchmarks/run.py` generates 300 synthetic traces with one injected culprit and reports top-1 culprit recovery. The checked-in result is produced by that script, not hand-entered.

## API

```python
from trajscope.core import Event, attribute
scores = attribute([Event('search', 'tool', False, 1800, .2)])
```

## Scope

This is an attribution engine, not a causal-identification theorem. Scores are useful for triage and trace comparison; they should not be read as proof that an event caused a production failure.

## Roadmap

- adapters for OpenTelemetry-style traces
- replay-backed counterfactual scoring
- HTML trace explorer

MIT licensed.

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the data flow and design boundaries.
