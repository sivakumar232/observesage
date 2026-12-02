# ObservaSage

> **Multi-Signal AI Root Cause Analysis (RCA) Framework**  
> Extending **LogSage** (*arXiv:2506.03691*) by combining **Logs + Metrics + Distributed Traces** with Telemetry-RAG, Topological Causal Fusion, and Structured LLM Diagnosis.

[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue.svg)]()
[![Pytest](https://img.shields.io/badge/pytest-55%20passed%20(1%20db--skip)-brightgreen.svg)]()
[![Pydantic](https://img.shields.io/badge/pydantic-v2-orange.svg)]()
[![Benchmark](https://img.shields.io/badge/benchmark-RCAEval%20(239%20cases)-purple.svg)]()
[![LLM](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash%20%2F%20Local%20RAG-blueviolet.svg)]()

---

## Table of Contents

1. [What Is ObservaSage? (Simple Overview)](#1-what-is-observasage-simple-overview)
2. [What We Are Doing & Why Logs Alone Fail](#2-what-we-are-doing--why-logs-alone-fail)
3. [How ObservaSage Works (End-to-End Architecture)](#3-how-observasage-works-end-to-end-architecture)
4. [Deep Dive Into Each Pipeline Stage](#4-deep-dive-into-each-pipeline-stage)
   - [Stage 1: Data Ingestion & Time Slicing](#stage-1-data-ingestion--time-slicing)
   - [Stage 2: Per-Signal Retrieval (Telemetry-RAG)](#stage-2-per-signal-retrieval-telemetry-rag)
   - [Stage 3: Multi-Signal Causal Fusion](#stage-3-multi-signal-causal-fusion)
   - [Stage 4: Elastic Token-Budgeted Prompt & LLM Diagnosis](#stage-4-elastic-token-budgeted-prompt--llm-diagnosis)
   - [Stage 5: Evaluation, Artifacts, Database & Web Dashboard](#stage-5-evaluation-artifacts-database--web-dashboard)
5. [Project Folder & File Map](#5-project-folder--file-map)
6. [Configuration Reference](#6-configuration-reference)
7. [Installation & Setup Guide (Linux & Windows)](#7-installation--setup-guide-linux--windows)
8. [Complete Guide to Testing & Running Everything](#8-complete-guide-to-testing--running-everything)
   - [Level 1: Automated Unit & Integration Tests (`pytest`)](#level-1-automated-unit--integration-tests-pytest)
   - [Level 2: End-to-End Data Integrity Verifier](#level-2-end-to-end-data-integrity-verifier)
   - [Level 3: Single-Incident CLI Diagnosis (`analyze.py`)](#level-3-single-incident-cli-diagnosis-analyzepy)
   - [Level 4: Batch Benchmark & 4-Way Ablation Study](#level-4-batch-benchmark--4-way-ablation-study)
   - [Level 5: Interactive Web Dashboard & REST/WebSocket API](#level-5-interactive-web-dashboard--restwebsocket-api)
   - [Level 6: Live Docker Microservices & Chaos Fault Injection](#level-6-live-docker-microservices--chaos-fault-injection)
9. [Verified Benchmark Results (4-Way Ablation on RE2-OB)](#9-verified-benchmark-results-4-way-ablation-on-re2-ob)
10. [Troubleshooting & FAQ](#10-troubleshooting--faq)
11. [Academic References & Further Reading](#11-academic-references--further-reading)

---

## 1. What Is ObservaSage? (Simple Overview)

Modern software applications are built as **microservices** — dozens of small, independent services (like `frontend`, `cartservice`, `paymentservice`, `checkoutservice`, and `redis-cart`) talking to each other over a network.

When something breaks in production or in a CI/CD pipeline:
- **The symptom** often appears at the top (for example, `frontend` returns a `500 Internal Server Error`).
- **The real cause** is often buried deep down (for example, `redis-cart` ran out of memory, or `paymentservice` is dropping network packets).

**ObservaSage** is an automated **Root Cause Analysis (RCA)** system that acts like an AI detective. Given an incident, it inspects all three pillars of observability:
1. **Logs** — What services printed to `stdout`/`stderr` (errors, exceptions, warnings).
2. **Metrics** — Numbers over time (CPU %, RAM usage, memory limits, network RX/TX, latency).
3. **Traces** — The request call graph showing which service called which service and where time or errors happened.

Instead of dumping hundreds of megabytes of raw logs and metrics into an LLM (which is slow, expensive, and noisy), ObservaSage:
1. **Filters and summarizes** each signal locally using statistical and graph algorithms (**Telemetry-RAG**).
2. **Cross-checks** all three signals using a **Topological Causal Fusion Engine** so downstream root causes are prioritized over upstream symptoms.
3. **Builds a compact prompt strictly under 2,500 tokens** and optionally sends it to **Google Gemini** to produce a structured JSON root cause report with remediation steps — or produces a deterministic local consensus report when running offline (`--no-llm`).

---

## 2. What We Are Doing & Why Logs Alone Fail

### The Base Paper: LogSage (`arXiv:2506.03691`)
ObservaSage builds on **LogSage** (*ByteDance & ECNU, 2025*), a research framework for CI/CD failure diagnosis using **logs alone**. We preserve LogSage's exact log-preprocessing pipeline:
- Mine log templates using **Drain3** (turning raw log lines with IPs/IDs/timestamps into generalized templates).
- Use **$x = 3$ recent passing runs** (or a pre-fault baseline window) to learn what "normal" logs look like, and flag **novel templates** that only appear during failure.
- Filter lines using the **12 LogSage paper keywords**: `fatal`, `fail`, `panic`, `error`, `exit`, `kill`, `no such file`, `err:`, `err!`, `failures:`, `exception`, `cannot`.
- Apply **asymmetric context expansion**: keep **$m = 3$ lines before** and **$n = 7$ lines after** each matching line ($n > m$, because stack traces follow the error line), plus benign health-probe filtering and multi-line stack-trace continuation.

### Where Logs Alone Fail (The 5 Edge Cases)
LogSage works well for code exceptions, **but logs alone fail in 5 common cloud/microservice scenarios**:

| Category | Plain-English Problem | Why Logs Alone Fail | How ObservaSage Solves It |
|---|---|---|---|
| **EC-1: OOM / Resource Exhaustion** | A container runs out of RAM or gets CPU-throttled. | The Linux kernel kills the process immediately (`SIGKILL`, exit `137`) before it can write a log explaining why. | **Metrics Processor**: Tracks memory growth slope ($dM/dt$), compares usage against container `cgroup` memory limits, and raises **TimeToOOM** ($< 300\text{s}$) alerts. |
| **EC-2: Flaky / Intermittent Latency** | Network delay or CPU contention slows requests down. | Requests may still succeed (`HTTP 200 OK`), so logs look identical to healthy runs. | **Metrics + Traces**: Uses robust **MAD** (Median Absolute Deviation) and CV-scaled adaptive thresholds ($\tau \in [2.5, 5.0]$) on metrics, plus trace $p99$ self-duration bottleneck detection. |
| **EC-3: Cascading Service Crash** | A downstream service dies, causing every caller above it to fail. | Upstream callers (`frontend`, `checkoutservice`) flood the logs with timeout/connection errors, hiding the real culprit. | **Trace Processor + Fusion**: Reconstructs the trace call tree (DAG), finds the **deepest failing leaf span** via DFS, and **dampens caller scores ($\times 0.60$)** while boosting the failing callee ($+2.0$). |
| **EC-4: Silent Data Corruption** | The system finishes with exit code `0`, but outputs wrong data (e.g., empty cart or `$0` total). | No error keywords or crashes appear in logs. | **Cross-Modal Triangulation**: Detects missing/abnormal throughput drops, payload anomalies, and novel log template shifts even without crash keywords. |
| **EC-5: Infrastructure Drift / Network Partition** | Network links drop packets, sockets congest, or DNS breaks. | App logs show vague timeouts without identifying the failing boundary or resource. | **Cross-Modal Fusion**: Correlates socket/network metrics with trace boundary errors and connection-refused log patterns. |

In addition to `EC-1` through `EC-5`, the schema (`src/schemas/rca_report.py`) defines `CODE_BUG` (standard application exceptions) and `UNKNOWN`.

---

## 3. How ObservaSage Works (End-to-End Architecture)

ObservaSage supports **two ways of getting telemetry**, both feeding into the **exact same analysis pipeline**:
- **Path A — Benchmark Replay (RCAEval)**: Reads real recorded microservice failure datasets (`RE2-OB`, `RE2-TT`, `RE3-OB`, `RE3-TT` — **239 tri-modal cases** total in `data/ground_truth/rcaeval/`). Used for reproducible testing, ablation studies, and accuracy scoring.
- **Path B — Live Docker Stack**: Runs a real 15-container OpenTelemetry microservices shop (`docker-compose.yml`), injects faults (`scripts/inject_fault.py`), runs synthetic user traffic (`scripts/run_pipeline.py`), and captures live Docker logs + Prometheus metrics + Jaeger traces (`scripts/collect_telemetry.py`).

```mermaid
flowchart TD
    classDef input fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#f8fafc
    classDef stage fill:#0f172a,stroke:#818cf8,stroke-width:2px,color:#f8fafc
    classDef signal fill:#0369a1,stroke:#38bdf8,stroke-width:2px,color:#f8fafc
    classDef fusion fill:#3730a3,stroke:#a5b4fc,stroke-width:2px,color:#f8fafc
    classDef out fill:#065f46,stroke:#34d399,stroke-width:2px,color:#f8fafc

    subgraph INGEST ["Stage 1: Data Ingestion (Two Input Paths)"]
        direction LR
        PA["Path A: RCAEval Dataset<br/>logs.parquet, metrics.parquet,<br/>traces.parquet, inject_time.txt<br/>(scripts/rcaeval_adapter.py)"]:::input
        PB["Path B: Live Docker Stack<br/>Docker Logs + Prometheus + Jaeger<br/>(scripts/collect_telemetry.py)"]:::input
    end

    SNAP[("Unified TelemetrySnapshot<br/>(Pydantic v2 Schema)<br/>• Pre-fault baseline window<br/>• Incident failure window<br/>• 5-second time buckets")]:::stage

    PA --> SNAP
    PB --> SNAP

    subgraph RAG ["Stage 2: Telemetry-RAG Retrieval (Per-Signal Localization)"]
        direction LR
        LOGS["Log Retriever (LogSage)<br/>• Drain3 template diffing<br/>• 12 error keywords<br/>• Probe filter + stack trace<br/>• m=3 before, n=7 after"]:::signal
        METRICS["Metric Retriever<br/>• Mean/Std Z-score & MAD<br/>• Adaptive threshold tau [2.5, 5.0]<br/>• Memory slope dM/dt<br/>• cgroup TimeToOOM (<300s)"]:::signal
        TRACES["Trace Retriever<br/>• Build span call-tree DAG<br/>• Self-duration calculation<br/>• Timeout inversion (>60%)<br/>• DFS deepest failing leaf"]:::signal
    end

    SNAP --> LOGS
    SNAP --> METRICS
    SNAP --> TRACES

    subgraph FUSE ["Stage 3 & 4: Causal Fusion, Budgeting & Diagnosis"]
        direction TB
        FUSION["FusionEngine (src/fusion/engine.py)<br/>• Weighted evidence scoring<br/>• Caller dampening (0.60x) & callee boost (+2.0)<br/>• Multi-signal consensus (1.35x / 1.75x)<br/>• Category likelihoods & calibrated confidence"]:::fusion
        PROMPT["Elastic Prompt Assembler (src/llm/prompt.py)<br/>• Anonymizes case ID (INC-SHA256) to stop leakage<br/>• Rolls unused token budget across signals<br/>• Strict cap < 2,500 BPE tokens (cl100k_base)"]:::fusion
        LLM["Diagnosis Engine<br/>• Live: GeminiRCAClient (temp=0.1, JSON schema)<br/>• Offline: Telemetry-RAG Consensus (--no-llm)<br/>• Optional Langfuse tracing"]:::fusion
        FUSION --> PROMPT --> LLM
    end

    LOGS --> FUSION
    METRICS --> FUSION
    TRACES --> FUSION

    subgraph OUTPUT ["Stage 5: Persistence, Evaluation & UI"]
        direction LR
        EVAL["Evaluation Harness<br/>Top@1, Top@3, MRR,<br/>Category Acc, Error Buckets"]:::out
        STORE["Artifacts & Database<br/>results/artifacts/*.json<br/>results/ablation_*.csv<br/>PostgreSQL JSONB (port 5433)"]:::out
        UI["FastAPI + WebSocket UI<br/>http://localhost:8000<br/>DAG, Metrics, Logs, Prompt"]:::out
    end

    LLM --> EVAL
    LLM --> STORE
    STORE --> UI
    EVAL --> UI
```

---

## 4. Deep Dive Into Each Pipeline Stage

### Stage 1: Data Ingestion & Time Slicing
- **Schema (`src/schemas/telemetry.py`)**: Every case (live or benchmark) is normalized into a validated Pydantic v2 `TelemetrySnapshot`, holding both `baseline` (healthy state) and `telemetry` (incident state) for logs, metrics, and traces, plus 5-second aligned `TimeBucketSummary` slices.
- **RCAEval Adapter (`scripts/rcaeval_adapter.py`)**:
  - Dynamically detects column names and normalizes timestamps across seconds, milliseconds, microseconds, nanoseconds, and ISO-8601 strings.
  - **Strict In-Sample Temporal Slicing** (prevents future data leakage):
    - **Baseline window**: $[T_{\text{inj}} - 600\text{s},\ T_{\text{inj}})$ — strictly before fault injection.
    - **Incident window**: $[T_{\text{inj}},\ T_{\text{inj}} + 300\text{s}]$ — during the active failure.
  - **Whole-Trace Sampling**: Preserves complete parent-child span chains per `traceID` instead of slicing spans individually, avoiding broken/orphan call trees.
- **Live Telemetry Collector (`scripts/collect_telemetry.py`)**: Reads a run metadata file (`*_meta.json`), pulls container logs via the Docker SDK, queries Prometheus PromQL over HTTP (CPU, memory RSS, memory usage, memory limit, network RX/TX), and fetches traces from the Jaeger REST API.

### Stage 2: Per-Signal Retrieval (Telemetry-RAG)

#### 1. Log Retriever (`src/log_processor/`)
- **Drain3 Miner (`miner.py`, `config/drain3.ini`)**: Masks IPs, UUIDs, timestamps, and integers (`sim_th = 0.4`, `depth = 4`, `max_children = 100`, `max_clusters = 1024`), trains on baseline logs, and flags any template in the incident window that never appeared in the baseline as **novel**.
- **Keyword Filter & Expansion (`filter.py`, `processor.py`)**:
  - Matches the 12 LogSage keywords (`fatal`, `fail`, `panic`, `error`, `exit`, `kill`, `no such file`, `err:`, `err!`, `failures:`, `exception`, `cannot`).
  - Filters out noisy health probes (`/healthz`, `/ready`, `/live`, `kube-probe`, `/metrics`) so probes do not push real stack traces out of the context window.
  - Expands **$m = 3$ lines before** and **$n = 7$ lines after** each trigger line, dynamically extending up to $n + 15$ lines when a multi-line stack trace is detected (Java, Python, Go, .NET), and merges overlapping windows.

#### 2. Metric Retriever (`src/metrics_processor/processor.py`)
- Computes both parametric (**mean & standard deviation**, `z_score`) and non-parametric (**median & MAD**, `robust_z_score`) baseline statistics per metric series.
- **Zero-Dispersion Guard**: If a baseline is completely flat ($\sigma \le 10^{-12}$ or $\text{MAD} \le 10^{-12}$, common in integer counters), it avoids dividing by a tiny epsilon so small `4 -> 6` changes do not fabricate fake `z = +5000` critical alerts.
- **Adaptive Thresholding**: Scales the Z-score trigger threshold $\tau \in [2.5, 5.0]$ dynamically using the baseline's Coefficient of Variation ($\text{CV} = |\sigma / \mu|$): noisy metrics need a higher threshold to avoid false alarms; stable metrics stay sensitive.
- **OOM & Slope Detection**: Fits linear regression slope ($dM/dt$ in bytes/sec) on memory metrics, correlates against container `cgroup` memory limits (`spec_memory_limit` / `memory_limit`), and triggers a critical OOM alert when usage is high or projected **TimeToOOM** is under `300s` (with urgent weighting under `180s`).

#### 3. Trace Retriever (`src/trace_processor/processor.py`)
- Reconstructs a **Directed Acyclic Graph (DAG)** of spans per trace using `CHILD_OF` / `FOLLOWS_FROM` references, and builds the global **`service_dependency_graph`** (`caller -> set[callee]`).
- Calculates each span's **self-duration** (`span_duration - sum(child_durations)`), preventing slow downstream children from making a healthy parent look slow.
- Flags spans with errors (`error=true`, `otel.status_code=ERROR`, HTTP `>= 500`, gRPC codes `2` UNKNOWN / `4` DEADLINE_EXCEEDED / `14` UNAVAILABLE, or span error logs).
- Detects **timeout/latency bottlenecks** against baseline $(service, operation)$ durations and **DFS deepest leaf culprit localization**: walks down failing call trees to find the deepest failing child rather than blaming the top-level caller.

### Stage 3: Multi-Signal Causal Fusion (`src/fusion/engine.py` & `config/fusion.yaml`)
The `FusionEngine` combines evidence from the three retrievers without hardcoding service names:

1. **Base Signal Scoring** (configurable in `config/fusion.yaml`):
   - **Logs**: `snippets * 1.0 + min(novel_templates, 10) * 2.5` (capped to avoid chatty-service bias).
   - **Metrics**: `+6.0` for OOM risk alerts; otherwise `3.0 * severity_multiplier` (`CRITICAL: 1.5`, `HIGH: 1.2`, `MEDIUM: 1.0`, `LOW: 0.5`).
   - **Traces**: `+5.0` for trace leaf culprit, plus `+2.0` extra (`leaf_depth_boost`) if `depth > 0`.
2. **Topological Causal Propagation**:
   - Using `service_dependency_graph`, if service `A` calls service `B` (`A -> B`) and `B` has active error/anomaly signals, `A`'s score is **dampened (`× 0.60`)** and `B` receives a **callee attribution boost (`+2.0`)**.
3. **Cross-Modal Consensus Multiplier**:
   - If **2 modalities** independently flag the same service: score **$\times 1.35$**.
   - If all **3 modalities** agree on the same service: score **$\times 1.75$**.
4. **Hypothesis Scoring & Margin-Calibrated Confidence**:
   - Scores likelihoods for `EC-1` through `EC-5` and `CODE_BUG` from signal patterns.
   - Computes noisy-OR evidence support $1 - \prod (1 - c_m)$, then scales by the **score separation margin** between the #1 and #2 candidate services so close ties produce lower confidence (bounded in `[0.50, 0.95]`).

### Stage 4: Elastic Token-Budgeted Prompt & LLM Diagnosis
- **Token Budgeting (`src/llm/prompt.py`)**:
  - Uses `tiktoken` (`cl100k_base`) with a local cache (`data/cache/`) for exact BPE counting (falls back safely to `len(text)//3` if `tiktoken` is unavailable).
  - Enforces `max_total_tokens: 2400` (`< 2,500` BPE ceiling, leaving room for system prompt overhead).
  - **Elastic Rollover Pool**: Allocates up to `45%` to Traces and `35%` to Metrics; any unused tokens automatically roll over into the Log section (and in `logs-only` mode, logs get the entire pool).
  - **Prompt Anonymization**: Hashes `run_id` into an opaque token (`INC-XXXXXXXX`) so dataset folder names (like `re2ob_checkoutservice_cpu_1`, which literally contain the answer!) never leak ground truth to the LLM.
- **LLM Client (`src/llm/client.py`)**:
  - Uses `google-genai` (`GEMINI_MODEL`, default `gemini-2.5-flash`) at `temperature=0.1` with strict JSON schema output matching `RCAReport`.
  - Includes exponential backoff retries for transient rate-limit/503/timeout errors and a schema-validation retry loop.
  - **Offline / Local Mode**: When running batch evaluations with `--no-llm` (or when `GEMINI_API_KEY` is unset without `--strict` / `--strict-live`), ObservaSage produces a deterministic `RCAReport` directly from the `FusionEngine` consensus (`TELEMETRY_RAG_LOCAL`), ensuring zero fabricated LLM claims.
- **Langfuse Observability (`src/llm/langfuse_tracer.py`)**:
  - Optional instrumentation wrapping pipeline stages (`logsage-log-processing`, `metrics-anomaly-detection`, `trace-causal-analysis`, `fusion-correlation-and-prompt`, `gemini-rca-generation`) and logging Top@1/Top@3/MRR scores. Completely zero-overhead no-op when Langfuse keys are not configured or `--no-langfuse` is passed.

### Stage 5: Evaluation, Artifacts, Database & Web Dashboard
- **Evaluation (`src/eval/metrics.py`, `src/eval/taxonomy.py`)**:
  - **Top@1 Accuracy**: Exact match between the #1 predicted service and the ground-truth service.
  - **Top@3 Accuracy**: Ground-truth service appears anywhere in the top 3 ranked candidates.
  - **MRR (Mean Reciprocal Rank)**: $\frac{1}{N}\sum \frac{1}{\text{rank}_i}$ (1.0 if #1, 0.5 if #2, 0.33 if #3, 0.0 if absent).
  - **Fault Category Match & Error Buckets**: Classifies every outcome into `hit`, `category_miss`, `ranking_miss`, `localization_miss`, or `localization_and_category_miss`.
- **Rich Diagnostic Artifacts (`src/schemas/artifact.py`)**:
  - Every run can save `results/artifacts/<case_id>/<mode>.json` containing stage timings, localized log snippets, metric alerts, trace culprit spans, per-service fusion votes/scores, exact prompt preview & token breakdown, `RCAReport`, and `EvaluationRecord`.
- **PostgreSQL Persistence (`src/db/postgres_store.py`)**:
  - Stores structured metrics and full `artifact_json` (`JSONB` with GIN index) in the `evaluation_results` table on host port **`5433`**.
- **Web Dashboard (`src/api/`)**:
  - FastAPI backend (`app.py`, `routes.py`, `websocket.py`) + single-page dashboard (`src/api/static/index.html`) featuring case filtering, side-by-side 4-mode ablation comparison, interactive call-graph DAG, metrics/logs/prompt inspection, and live WebSocket re-runs.

---

## 5. Project Folder & File Map

```
final_year_project/
├── config/
│   ├── fusion.yaml                  # Fusion weights, graph propagation, metric thresholds, prompt pool ratios
│   ├── drain3.ini                   # Drain3 log parser depth, similarity threshold, and regex masking rules
│   ├── prometheus.yml               # Prometheus scrape config (5s interval for cAdvisor & OTel Collector)
│   ├── otel-collector-config.yml    # OpenTelemetry Collector OTLP -> Jaeger + Prometheus pipelines
│   └── demo.flagd.json              # Feature flag definitions for live OpenTelemetry demo fault injection
│
├── scripts/
│   ├── rcaeval_adapter.py           # Converts RCAEval parquet/csv cases into TelemetrySnapshot (in-sample slicing)
│   ├── download_rcaeval.py          # Downloads 239 tri-modal cases from HuggingFace (phamquiluan/RCAEval)
│   ├── analyze.py                   # CLI to diagnose a single JSON telemetry snapshot (live Gemini or offline)
│   ├── evaluate_rcaeval.py          # Standalone benchmark runner for pre-converted snapshots or raw cases
│   ├── verify_pipeline.py           # End-to-end integrity verifier (leakage, temporal bounds, CSV/artifact sync)
│   ├── migrate_to_postgres.py       # Imports results/artifacts/*.json and results/ablation_*.csv into PostgreSQL
│   ├── check_stack.py               # Verifies live Docker containers + Prometheus/Jaeger/cAdvisor/Frontend URLs
│   ├── inject_fault.py              # Chaos fault injector for live Docker stack (EC-1 through EC-5 + clear)
│   ├── run_pipeline.py              # Synthetic checkout traffic simulator against the live Docker demo app
│   └── collect_telemetry.py         # Pulls Docker logs + Prometheus metrics + Jaeger traces into *_telemetry.json
│
├── src/
│   ├── schemas/                     # Pydantic v2 models: TelemetrySnapshot, Evidence, RCAReport, CaseAnalysisArtifact
│   ├── log_processor/               # DrainBaselineMiner (Drain3), LogSage keyword/probe/stack filter, LogSageProcessor
│   ├── metrics_processor/           # Z-score, Robust MAD, CV-scaled adaptive tau, memory slope, TimeToOOM
│   ├── trace_processor/             # Span DAG builder, self-duration, timeout inversion, DFS leaf localization
│   ├── fusion/                      # FusionEngine (causal damping, consensus multipliers, calibrated confidence)
│   ├── rag/                         # TelemetryRAGRetriever (coordinates all 3 processors + Fusion + Prompt)
│   ├── llm/                         # GeminiRCAClient, elastic BPE prompt builder, Langfuse tracer wrapper
│   ├── eval/                        # RCAEval taxonomy mapping, Top@1/Top@3/MRR scoring, error bucket stats
│   ├── pipeline/                    # ObservaSagePipeline batch orchestrator with resume, caching & artifact export
│   ├── db/                          # PostgresStore (schema DDL, JSONB upsert, mode summary queries)
│   └── api/                         # FastAPI app, REST endpoints (/api/*), WebSocket (/ws/diagnose), static UI
│
├── tests/                           # 12 pytest test modules (56 total test cases)
├── data/
│   ├── ground_truth/rcaeval/        # 239 downloaded RCAEval tri-modal case folders + cases.parquet
│   ├── baselines/                   # Cached Drain3 baseline templates (drain3_baseline_templates.json)
│   ├── runs/                        # Live stack captured runs (success/ and failed/)
│   └── cache/                       # Local tiktoken BPE cache for offline token counting
│
├── results/
│   ├── ablation_*.csv               # Per-case benchmark scores for logs-only, logs-metrics, logs-traces, fusion
│   ├── case_comparison.csv          # Side-by-side comparison across all 4 modes
│   ├── paper_table.md               # Generated Markdown summary table + per-fault breakdown
│   └── artifacts/<case_id>/         # Per-case JSON diagnostic artifacts (<mode>.json)
│
├── docs/                            # Technical deep-dive documentation (END_TO_END_SYSTEM.md, plans)
├── explainer/                       # Step-by-step plain-English walkthrough notes (00–09)
├── docker-compose.yml               # 15-service live OTel demo stack + observasage-postgres (port 5433)
├── pyproject.toml                   # Python 3.11+ package spec, dependencies, ruff config
├── requirements.txt                 # Pip requirements
└── .env.example                     # Environment variable template
```

---

## 6. Configuration Reference

### Environment Variables (`.env`)
Copy `.env.example` to `.env` and customize as needed:

| Variable | Default / Example | Required? | Purpose |
|---|---|---|---|
| `GEMINI_API_KEY` | `your_gemini_api_key_here` | Optional (Required for live LLM / `--strict`) | Google Gemini API key. If omitted, local Telemetry-RAG consensus is used (`--no-llm`). |
| `GEMINI_MODEL` | `gemini-2.5-flash` | Optional | Gemini model name used by `GeminiRCAClient`. |
| `DATABASE_URL` | `postgresql://observasage:observasage_secret@localhost:5433/observasage` | Optional | PostgreSQL connection string for persisted artifacts & dashboard queries. |
| `PROMETHEUS_URL` | `http://localhost:9090` | Live stack only | Prometheus HTTP API endpoint. |
| `JAEGER_URL` | `http://localhost:16686` | Live stack only | Jaeger UI / trace query endpoint. |
| `OTEL_COLLECTOR_URL` | `http://localhost:4317` | Live stack only | OTLP gRPC collector endpoint. |
| `FRONTEND_URL` | `http://localhost:8080` | Live stack only | Demo shop frontend endpoint for `run_pipeline.py`. |
| `LOGSAGE_SUCCESS_HISTORY_COUNT` | `3` | Optional | Number of passing baseline runs ($x$) used by Drain3 when no in-sample baseline exists. |
| `LOGSAGE_CONTEXT_BEFORE_M` | `3` | Optional | Log lines kept before an error match ($m$). |
| `LOGSAGE_CONTEXT_AFTER_N` | `7` | Optional | Log lines kept after an error match ($n$). |
| `LOGSAGE_MAX_TOKEN_BUDGET` | `2500` | Optional | Maximum log processor budget env override (`LogSageProcessor` defaults to `1500` if unset; `Prompt` enforces `< 2500`). |
| `LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY` / `LANGFUSE_HOST` | `https://cloud.langfuse.com` | Optional | Enables Langfuse LLM/pipeline tracing when real keys are set. |

### Algorithm Config (`config/fusion.yaml`)
Tune fusion weights, graph damping, metric thresholds, and prompt budget fractions without changing Python code:
- `fusion.weights`: `trace_leaf: 5.0`, `metric_oom: 6.0`, `metric_alert: 3.0`, `log_novel: 2.5`, `log_snippet: 1.0`
- `fusion.graph`: `caller_dampening: 0.60`, `callee_boost: 2.0`, `leaf_depth_boost: 2.0`
- `fusion.consensus`: `two_modalities_multiplier: 1.35`, `three_modalities_multiplier: 1.75`
- `metrics.thresholds`: `z_threshold: 3.0`, `oom_slope_bytes_per_sec: 50000.0`, `urgent_oom_window_sec: 180.0`, `max_alerts: 10`, `max_metric_tokens: 500`
- `prompt`: `max_total_tokens: 2400`, `system_prompt_overhead: 300`, `fixed_overhead: 120`, `trace_pool_fraction: 0.45`, `metric_pool_fraction: 0.35`

---

## 7. Installation & Setup Guide (Linux & Windows)

### Prerequisites
- **Python 3.11 or 3.12** (`python3 --version`)
- **Git** (`git --version`)
- **Docker & Docker Compose** *(optional — only needed for PostgreSQL storage or the live microservices fault-injection stack; all unit tests, CLI analysis, and RCAEval batch benchmarks run purely in Python without Docker)*

### Step 1: Clone & Create a Virtual Environment

**Linux / macOS:**
```bash
git clone https://github.com/sivakumar232/observesage.git
cd observesage

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/sivakumar232/observesage.git
cd observesage

python -m venv .venv
.\.venv\Scripts\Activate.ps1
# If PowerShell blocks script activation, run:
# Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

pip install -r requirements.txt
```

> **Tip:** If you use `uv`, you can run `uv sync` instead of `venv` + `pip`, and prefix commands with `uv run`.

### Step 2: Configure `.env`
```bash
# Linux
cp .env.example .env

# Windows (PowerShell)
copy .env.example .env
```
Edit `.env` if you want to add a `GEMINI_API_KEY` or `LANGFUSE_*` keys. You do **not** need any API keys to run the test suite, local Telemetry-RAG evaluation, or the Web Dashboard.

### Step 3: Download the RCAEval Benchmark Dataset *(if not already present)*
If `data/ground_truth/rcaeval/` does not yet contain the cases:
```bash
# Preview what will be downloaded (239 tri-modal cases across RE2-OB, RE2-TT, RE3-OB, RE3-TT)
python scripts/download_rcaeval.py --dry-run

# Download just the RE2-OB suite (90 cases)
python scripts/download_rcaeval.py --suite RE2-OB

# Or download all 239 tri-modal cases
python scripts/download_rcaeval.py
```

### Step 4: Start PostgreSQL & Migrate Artifacts *(Optional, for DB-backed Dashboard & DB Test)*
```bash
docker compose up -d postgres
docker compose ps   # Verify observasage-postgres is Up (healthy) on port 5433

# Load existing results/ablation_*.csv and results/artifacts/* into PostgreSQL
python scripts/migrate_to_postgres.py
```

---

## 8. Complete Guide to Testing & Running Everything

You can test ObservaSage at **6 progressively deeper levels** — from fast 15-second unit tests all the way up to live chaos engineering on 15 Docker containers.

---

### Level 1: Automated Unit & Integration Tests (`pytest`)

This is the fastest way to verify that every algorithm and module in the codebase works properly.

```bash
# Run the full test suite (verbose)
pytest tests/ -v
```
*(Or `.venv/bin/pytest tests/ -v` on Linux / `.\.venv\Scripts\pytest.exe tests\ -v` on Windows)*

**Verified Output (without PostgreSQL running):**
- **55 passed, 1 skipped** (56 total tests across 12 files, ~15–18 seconds).
- The 1 skipped test is `tests/test_postgres_store.py::test_postgres_store_roundtrip`, which automatically skips if `observasage-postgres` (port `5433`) is not running. Start Postgres with `docker compose up -d postgres` to run all **56/56** tests.

**What Each Test File Verifies:**

| Test File | Tests | What It Checks |
|---|---|---|
| `tests/test_log_processor.py` | 6 | 12 paper keywords, `m=3`/`n=7` asymmetric context, Drain3 baseline mining & novel diffing, probe filtering, dynamic stack-trace continuation, end-to-end `LogSageProcessor`. |
| `tests/test_metrics_processor.py` | 7 | Service name extraction, Z-score spike detection, memory slope (`dM/dt`), latency anomalies, non-parametric MAD Z-score, cgroup `TimeToOOM`, CV-scaled adaptive threshold $\tau$. |
| `tests/test_trace_processor.py` | 5 | Service extraction from span tags, DFS deepest leaf culprit in cascading failures, clean trace handling, dependency graph & timeout inversion, baseline latency bottlenecks. |
| `tests/test_fusion_and_prompt.py` | 8 | `tiktoken` BPE counting & truncation, `< 2,500` token cap across all 4 modes, leaf culprit priority, caller dampening (`0.60x`), Bayesian confidence calibration, EC-4 silent failure ceiling, `config/fusion.yaml` loading. |
| `tests/test_llm_client_and_analyze.py` | 4 | Strict API key requirement in `GeminiRCAClient`, `culprit_services` schema sync, tri-modal pipeline integration, `TelemetryRAGRetriever` end-to-end retrieval. |
| `tests/test_langfuse_tracer.py` | 5 | Zero-overhead bypass when disabled/placeholder keys, configured client helpers, sync/async `@observe_if_configured`, full multi-stage span instrumentation. |
| `tests/test_rcaeval_adapter.py` | 4 | Multi-unit timestamp normalization, case-insensitive column detection, strict in-sample baseline vs incident slicing, snapshot save/reload roundtrip. |
| `tests/test_schemas.py` | 3 | Deserialization of real telemetry JSON, `LogEvidence`/`MetricEvidence`/`TraceEvidence` models, `RCAReport` serialization. |
| `tests/test_evaluation_harness.py` | 5 | RCAEval fault taxonomy mapping, Top@1/Top@3/MRR scoring, summary aggregation & Markdown table generation, all 4 ablation modes, error buckets. |
| `tests/test_pipeline_orchestrator.py` | 4 | Case discovery & batch execution, staged pipeline & artifact JSON roundtrip, silent partial-telemetry fallback, `--backfill-artifacts` behavior. |
| `tests/test_api.py` | 4 | `/api/health`, `/api/cases`, `/` HTML serving, `/api/analyze` & path-traversal security checks, `/ws/diagnose` WebSocket stream, inline JS syntax validity in `index.html`. |
| `tests/test_postgres_store.py` | 1 | PostgreSQL table creation, `CaseAnalysisArtifact` JSONB upsert/load, mode summary query *(skips if Postgres is offline)*. |

**Run a single test file while developing:**
```bash
pytest tests/test_fusion_and_prompt.py -v
pytest tests/test_api.py -v
```

---

### Level 2: End-to-End Data Integrity Verifier

`scripts/verify_pipeline.py` runs independent sanity checks on live case slicing and on persisted artifacts/CSVs to verify:
1. Baseline logs, metrics, and traces occur **strictly before** `inject_time`.
2. Trace trees have low/zero orphan span rates (whole-trace sampling worked).
3. Prompt BPE token counts are strictly `< 2,500`.
4. Every artifact JSON matches its corresponding CSV row and **does not leak the case ID** inside the LLM prompt.

```bash
# Verify a specific RCAEval case + all saved artifacts in results/
python scripts/verify_pipeline.py --case re2ob_checkoutservice_cpu_1

# Verify only the case conversion (skip scanning results/artifacts/)
python scripts/verify_pipeline.py --case re2ob_checkoutservice_cpu_1 --skip-artifacts
```

---

### Level 3: Single-Incident CLI Diagnosis (`analyze.py`)

Run root cause analysis on any single saved JSON telemetry snapshot (`data/runs/failed/*_telemetry.json`) and view a formatted report in your terminal.

```bash
# Full tri-modal fusion (uses Gemini if GEMINI_API_KEY is set, otherwise local Telemetry-RAG consensus)
python scripts/analyze.py --telemetry-file data/runs/failed/re2ob_checkoutservice_cpu_1_telemetry.json --mode fusion

# Inspect internal retrieved evidences and the exact <2500-token prompt
python scripts/analyze.py --telemetry-file data/runs/failed/re2ob_checkoutservice_cpu_1_telemetry.json --mode fusion --verbose

# Test another ablation mode (e.g., logs-only LogSage baseline)
python scripts/analyze.py --telemetry-file data/runs/failed/re2ob_checkoutservice_cpu_1_telemetry.json --mode logs-only

# Require live Gemini API call (fails cleanly instead of falling back if key is missing/invalid)
python scripts/analyze.py --telemetry-file data/runs/failed/re2ob_checkoutservice_cpu_1_telemetry.json --mode fusion --strict
```

---

### Level 4: Batch Benchmark & 4-Way Ablation Study

Use `src.pipeline.orchestrator` (recommended, full artifact + resume + comparison export) to evaluate RCAEval cases across all 4 modes:
- `logs-only` (LogSage baseline)
- `logs-metrics` (Logs + Metrics)
- `logs-traces` (Logs + Traces)
- `fusion` (Full ObservaSage tri-modal fusion)

```bash
# Quick dry-run on 5 RE2-OB cases locally (no LLM calls, no Langfuse overhead)
python -m src.pipeline.orchestrator --suite RE2-OB --modes fusion --limit 5 --no-llm --no-langfuse

# Full 4-way ablation benchmark on all 90 RE2-OB cases (local deterministic mode)
python -m src.pipeline.orchestrator \
  --suite RE2-OB \
  --modes logs-only logs-metrics logs-traces fusion \
  --no-llm \
  --no-langfuse \
  --no-resume

# Resume an interrupted run and backfill any missing JSON artifacts
python -m src.pipeline.orchestrator --suite RE2-OB --modes fusion --backfill-artifacts --no-llm

# Run with live Gemini LLM inference (requires GEMINI_API_KEY in .env)
python -m src.pipeline.orchestrator --suite RE2-OB --modes fusion --limit 10 --strict-live
```

**Generated Outputs in `results/`:**
- `results/ablation_logs_only.csv`, `ablation_logs_metrics.csv`, `ablation_logs_traces.csv`, `ablation_fusion.csv`
- `results/case_comparison.csv` — side-by-side results per case
- `results/paper_table.md` — publication-ready Markdown summary tables
- `results/artifacts/<case_id>/<mode>.json` — full inspectable diagnostic artifacts

*(You can also run the standalone snapshot evaluator `python scripts/evaluate_rcaeval.py --mode fusion --limit 10` for pre-converted JSON files in `data/runs/failed/`.)*

---

### Level 5: Interactive Web Dashboard & REST/WebSocket API

Launch the FastAPI backend and browser UI:
```bash
# Linux / macOS
uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload

# Windows (PowerShell)
python -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000 --reload
```
Open **`http://localhost:8000`** in your browser.

**What You Can Inspect in the Dashboard:**
- **Case Explorer**: Browse discovered RCAEval cases, filter by suite (`RE2-OB`, `RE2-TT`, `RE3-OB`, `RE3-TT`) or fault (`cpu`, `mem`, `delay`, `loss`, `disk`, `socket`), and see hit/miss badges.
- **Signals & Causal Fusion**: View localized Drain3 log snippets, metric Z-score / slope / TimeToOOM alerts, and fusion candidate scores.
- **Call Graph DAG**: Inspect service-to-service caller/callee dependencies and trace bottleneck/leaf culprit spans.
- **Prompt & Token Budget**: Inspect the exact anonymized `< 2,500`-token prompt and per-signal token breakdown (`traces`, `metrics`, `logs`).
- **Live Re-Run & 4-Mode Comparison**: Run a case live over WebSocket (`/ws/diagnose`) and compare `logs-only`, `logs-metrics`, `logs-traces`, and `fusion` side by side.

**Key API Endpoints (can also be tested via `http://localhost:8000/docs` or `curl`):**
- `GET /health` — FastAPI liveness check
- `GET /api/health` — Discovered cases count & evaluated count
- `GET /api/cases?suite=RE2-OB&mode=fusion&limit=50&offset=0` — Paginated case list with scores
- `GET /api/case/{case_id}` — Case metadata, ground truth, and available artifacts
- `GET /api/case/{case_id}/analysis?mode=fusion` — Full `CaseAnalysisArtifact` payload (add `&recompute=true` to re-run)
- `GET /api/case/{case_id}/compare` — Side-by-side 4-mode comparison for one case
- `POST /api/analyze` — Run or fetch canonical RCA (`{"case_id": "...", "mode": "fusion", "use_llm": false}`)
- `GET /api/evaluate?mode=fusion` & `GET /api/compare` — Aggregate metrics and fault-type breakdowns
- `WS /ws/diagnose` — Streaming stage-by-stage live diagnosis

---

### Level 6: Live Docker Microservices & Chaos Fault Injection

To test ObservaSage against **real running containers** instead of replay datasets:

1. **Start the full 15-container microservices + observability stack:**
   ```bash
   docker compose up -d
   ```
   This starts: `cadvisor` (`:8081`), `prometheus` (`:9090`), `jaeger` (`:16686`), `otel-collector` (`:8889`, `:4317`, `:4318`), `flagd` (`:8013`), `redis-cart` (`:16379`), `cartservice`, `productcatalogservice`, `quoteservice`, `shippingservice`, `emailservice`, `currencyservice`, `paymentservice`, `checkoutservice`, `frontend` (`:8080`), and `observasage-postgres` (`:5433`).

2. **Verify all containers and endpoints are healthy:**
   ```bash
   python scripts/check_stack.py
   ```

3. **Capture a healthy baseline run (repeat 3 times if training fresh Drain3 templates):**
   ```bash
   python scripts/run_pipeline.py --scenario normal
   # Note the saved meta file path printed at the end, e.g. data/runs/success/run_..._meta.json
   python scripts/collect_telemetry.py --meta-file data/runs/success/<run_id>_meta.json
   ```

4. **List and inject a chaos fault:**
   ```bash
   # See all available EC-1 through EC-5 chaos scenarios
   python scripts/inject_fault.py --list

   # Example: Restrict cartservice RAM to 25MB (EC-1 OOM kill)
   python scripts/inject_fault.py --scenario oom_cart
   ```

5. **Trigger the failure, collect live telemetry, and diagnose it:**
   ```bash
   python scripts/run_pipeline.py --scenario oom_cart
   python scripts/collect_telemetry.py --meta-file data/runs/failed/<run_id>_meta.json
   python scripts/analyze.py --telemetry-file data/runs/failed/<run_id>_telemetry.json --mode fusion --verbose
   ```

6. **Always restore the healthy stack when done:**
   ```bash
   python scripts/inject_fault.py --scenario clear
   ```

---

## 9. Verified Benchmark Results (4-Way Ablation on `RE2-OB`)

Evaluated across all **90 tri-modal `RE2-OB` (Online Boutique)** benchmark cases in `results/paper_table.md` under deterministic local Telemetry-RAG mode (`TELEMETRY_RAG_LOCAL`, `--no-llm`):

### Overall 4-Way Comparison (90 Cases)

| Mode | Signals Used | Cases | Top@1 Accuracy | Top@3 Accuracy | MRR | Category Acc |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `logs-only` | LogSage Drain3 Baseline | 90 | 10.00% | 10.00% | 0.1000 | 0.00% |
| `logs-metrics` | Logs + Prometheus/cAdvisor Metrics | 90 | 60.00% | 93.33% | 0.7481 | 54.44% |
| `logs-traces` | Logs + Jaeger Span DAG | 90 | 24.44% | 30.00% | 0.2722 | 26.67% |
| **`fusion`** | **ObservaSage (Logs + Metrics + Traces)** | **90** | **71.11%** | **96.67%** | **0.8296** | **42.22%** |

### Per-Fault Breakdown in `fusion` Mode (`RE2-OB`, 15 Cases per Fault)

| Fault Type | Cases | Top@1 Accuracy | Top@3 Accuracy | MRR | Fault Class Acc |
|---|:---:|:---:|:---:|:---:|:---:|
| **CPU** | 15 | 80.00% | 86.67% | 0.833 | 100.00% |
| **DELAY** | 15 | 73.33% | 100.00% | 0.856 | 100.00% |
| **DISK** | 15 | 80.00% | 100.00% | 0.889 | 0.00% |
| **LOSS** | 15 | 46.67% | 100.00% | 0.711 | 46.67% |
| **MEM** | 15 | 60.00% | 93.33% | 0.756 | 6.67% |
| **SOCKET** | 15 | 86.67% | 100.00% | 0.933 | 0.00% |
| **Overall** | **90** | **71.11%** | **96.67%** | **0.830** | **42.22%** |

### Key Takeaways (In Simple Terms)
1. **Logs alone fail on infrastructure faults (`10.00%` Top@1)**: CPU stress and socket congestion scored `0.00%` Top@1 with logs alone because services rarely log low-level kernel/network bottlenecks.
2. **Adding metrics unlocks huge gains (`60.00%` Top@1, `93.33%` Top@3)**: Z-scores, MAD, and memory slope immediately highlight stressed containers.
3. **Full tri-modal fusion is strongest (`71.11%` Top@1, `96.67%` Top@3, `0.8296` MRR)**: Combining trace topology (caller dampening + leaf attribution) with metrics and logs outperforms every single- and two-signal configuration.
4. **Honest limitation to note in documentation**: In `TELEMETRY_RAG_LOCAL` mode, service localization (`Top@3 = 96.67%`) is very strong, while heuristic fault-category classification (`Category Acc = 42.22%`, e.g., `DISK` and `SOCKET` mapping into latency/other buckets without live LLM reasoning) remains an open area for improvement and live Gemini evaluation. See `docs/END_TO_END_SYSTEM.md` for a detailed audit.

---

## 10. Troubleshooting & FAQ

- **`1 skipped` in `pytest tests/ -v` (`test_postgres_store_roundtrip`)**:
  - **Cause**: PostgreSQL is not running on port `5433`.
  - **Fix**: Start it with `docker compose up -d postgres` and re-run `pytest tests/ -v`. All 56 tests will run.
- **PostgreSQL port conflict**:
  - ObservaSage maps PostgreSQL to host port **`5433`** (instead of `5432`) in `docker-compose.yml` specifically to avoid clashing with any local Postgres installation.
- **`GEMINI_API_KEY not configured` warning**:
  - Not an error unless you pass `--strict` or `--strict-live`. ObservaSage automatically falls back to deterministic local Telemetry-RAG + Fusion consensus (`TELEMETRY_RAG_LOCAL`). To enable live Gemini inference, set `GEMINI_API_KEY` in `.env`.
- **PowerShell refuses `.venv\Scripts\Activate.ps1` on Windows**:
  - Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that PowerShell terminal, then activate again.
- **Live `inject_fault.py` `tc_netem` scenarios (`latency_*`) fail in Docker**:
  - Network traffic shaping (`tc netem`) requires `NET_ADMIN` / `iproute2` inside the target container or host permissions; Docker-level scenarios (`oom_*`, `cpu_throttle_*`, `crash_*`, `flag_*`, `net_partition_*`) work with standard Docker socket access.
- **Want zero external telemetry calls during batch testing?**
  - Always pass `--no-llm --no-langfuse` to `python -m src.pipeline.orchestrator`.

---

## 11. Academic References & Further Reading

### Academic Papers
1. **LogSage**: Xu et al., *"LogSage: An LLM-Based Framework for CI/CD Failure Detection and Remediation with Industrial Validation"*, [arXiv:2506.03691](https://arxiv.org/abs/2506.03691), ByteDance & ECNU, 2025.
2. **RCAEval Benchmark**: Pham et al., *"RCAEval: An Empirical Benchmark for Root Cause Analysis on Microservice Systems"*, ACM/IEEE ICSE / FSE, 2025.
3. **Drain3**: He et al., *"Drain: An Online Log Parsing Approach with Fixed Depth Tree"*, IEEE ICWS, 2017.
4. **OpenTelemetry Demo / Google Online Boutique**: [GoogleCloudPlatform/microservices-demo](https://github.com/GoogleCloudPlatform/microservices-demo) & OpenTelemetry Demo (`otel/demo:1.9.0`).

### Internal Project Docs
- [`docs/END_TO_END_SYSTEM.md`](docs/END_TO_END_SYSTEM.md) — Deep technical internals, math, verification protocol, and known defects/risks audit.
- [`explainer/00_README.md`](explainer/00_README.md) — Modular plain-English study notes (`01` through `09`).
