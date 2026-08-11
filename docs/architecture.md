# Architecture

```mermaid
flowchart LR
  A[JSON trace] --> B[Event graph]
  B --> C[Direct risk]
  B --> D[Downstream propagation]
  C --> E[Attribution ranking]
  D --> E
  E --> F[Critical suspect path]
```

The scoring core is intentionally separate from trace parsing so future OpenTelemetry or framework adapters do not change attribution semantics.
