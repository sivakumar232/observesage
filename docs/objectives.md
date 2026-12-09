# Research Aim and Objectives

**Aim:** To design, implement and evaluate a multi-signal root-cause-analysis framework that combines logs, metrics and traces to rank the root-cause service and produce an evidence-grounded diagnosis within a strict token budget.

**O1:** Build a reproducible telemetry environment using Docker Compose and the OpenTelemetry demo, and replay 90 RCAEval RE2-OB cases through a common `TelemetrySnapshot` schema.

**O2:** Implement a LogSage-faithful log module using Drain3 templates from three success runs, the twelve failure keywords, three-line-before / seven-line-after context expansion, and token pruning.

**O3:** Implement metric analysis (z-score, robust-z, adaptive thresholds, memory slope, TimeToOOM) and trace analysis (span DAGs, self-duration, p99 bottlenecks, leaf-culprit DFS).

**O4:** Fuse the three signals into ranked per-service scores, build an anonymised prompt under 2,500 tokens, and generate a schema-validated report using Gemini or a deterministic local fallback.

**O5:** Evaluate logs-only, logs + metrics, logs + traces and full fusion on 90 RE2-OB cases using Top@1, Top@3, MRR, category accuracy and latency, with bootstrap confidence intervals and a McNemar test.
