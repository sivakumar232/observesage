# A Review Report on

# OBSERVASAGE: A MULTI-SIGNAL AI FRAMEWORK FOR ROOT CAUSE ANALYSIS OF MICROSERVICE AND CI/CD FAILURES

Submitted in partial fulfillment of the requirements for the award of the degree of

**BACHELOR OF TECHNOLOGY**

in

**COMPUTER SCIENCE & ENGINEERING**

by

| Roll Number | Name |
|---|---|
| 24B95A6112 | Mynam Bhuvaneswari |
| 24B95A6114 | Paidimarla Adithya |
| 23B91A61I9 | Vemuri Sivakumar |
| 23B91A61H1 | Somarouthu Sai Siddardha |

Under the esteemed guidance of

**Smt. M. Jeevana Sujitha**

DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING

**S. R. K. R. ENGINEERING COLLEGE (AUTONOMOUS)**

[Recognized by A.I.C.T.E., New Delhi and Affiliated to JNTUK]
(Accredited by N.B.A., A.I.C.T.E., New Delhi)

**BHIMAVARAM — 534204**

**2023–2027**

**Date of Review: 10/12/2026**

---

# S.R.K.R. ENGINEERING COLLEGE (A) BHIMAVARAM – 534204

## DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING

### CERTIFICATE

This is to certify that the thesis/dissertation entitled **“ObservaSage: A Multi-Signal AI Framework for Root Cause Analysis of Microservice and CI/CD Failures”** is being submitted by Mynam Bhuvaneswari (24B95A6112), Paidimarla Adithya (24B95A6114), Vemuri Sivakumar (23B91A61I9) and Somarouthu Sai Siddardha (23B91A61H1) in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in the Department of Computer Science & Engineering, Sagi Rama Krishnam Raju Engineering College (A), Bhimavaram. It is a record of bonafide work carried out by the candidates under my supervision during the academic year 2023–2027.

The results presented in this thesis have been verified and are found to be satisfactory. The results embodied in this thesis have not been submitted to any university for the award of any degree or diploma.

| | | |
|---|---|---|
| Supervisor | Panel Member-1 | Panel Member-2 |
| Smt. M. Jeevana Sujitha | (Name) | (Name) |

**Date of Review: 10/12/2026**

---

# ABSTRACT

Microservice and CI/CD failures rarely announce their cause at the point where they become visible. A single user request crosses several independently deployed services; when it fails, the first error is often a symptom produced by an upstream caller, while the initiating fault appears in resource counters, network behaviour, or the shape of the request's call tree. Logs alone therefore fail in five recurring situations: process termination before a diagnostic line is written (out-of-memory), latency that still returns success, cascading failures that flood callers with downstream errors, silent data corruption, and infrastructure or network partition events that application code cannot observe.

**ObservaSage** is a multi-signal root cause analysis (RCA) framework that extends **LogSage** (*arXiv:2506.03691*) from logs-only diagnosis to the fusion of **logs, metrics and distributed traces**. The framework supports two interchangeable ingestion paths that feed one analysis pipeline: (i) deterministic replay of the **RCAEval** benchmark, and (ii) a live fifteen-container OpenTelemetry demo stack instrumented with Docker, Prometheus and Jaeger. Every case is normalised into a typed `TelemetrySnapshot` and split into a pre-injection baseline `[T_inj − 600 s, T_inj)` and an incident window `[T_inj, T_inj + 300 s]`, with whole-trace sampling so that parent–child span chains are never broken.

The log stage preserves the LogSage specification: **Drain3** template mining on recent successful runs (`x = 3`), novelty detection against the healthy template set, the twelve paper keywords, asymmetric context expansion of **m = 3 lines before and n = 7 lines after** a trigger line, health-probe suppression, and window merging. The metric stage computes parametric (mean, standard deviation) and non-parametric (median, MAD) baselines, bounded z and robust-z scores, a coefficient-of-variation-scaled adaptive threshold `τ ∈ [2.5, 5.0]`, and a linear memory-growth slope projected against cgroup limits to estimate **TimeToOOM**. The trace stage reconstructs the span DAG, computes exclusive **self-duration**, inverts timeouts to the child that consumed the parent's time, compares self-duration with baseline p99, and localises the **deepest failing leaf** as the candidate culprit.

A deterministic fusion engine then scores every service, dampens a caller whose callees carry stronger evidence (`× 0.60`), boosts the implicated callee (`+ 2.0`), rewards cross-modal agreement (`× 1.35` for two modalities, `× 1.75` for three), ranks candidates, and estimates the failure category and a confidence value from noisy-OR evidence support and the score margin between the first and second candidates. The evidence is compressed into an **anonymised prompt bounded by 2,400 BPE tokens** (`cl100k_base`), with a 300-token reserve for the system instruction, so the complete request remains strictly below the project's 2,500-token ceiling. Diagnosis is performed either by **Gemini 2.5 Flash** with schema-constrained JSON output or by a deterministic local Telemetry-RAG consensus when no API key is configured.

The framework was evaluated in a recorded four-way ablation on the tri-modal **RE2-OB** suite of RCAEval (90 cases, 15 per fault type). Logs-only reaches **10.00 % Top@1**; logs + metrics reaches **60.00 %**; logs + traces reaches **24.44 %**; full fusion reaches **71.11 % Top@1**, **96.67 % Top@3** and **0.8296 MRR**. Failure-category accuracy is **42.22 %**, with CPU and network-delay cases classified correctly but memory, disk and socket cases collapsing into the latency category; this is reported as the principal open problem rather than concealed. All reported figures were produced by the deterministic local mode (`TELEMETRY_RAG_LOCAL`), not by live LLM inference; live Gemini diagnosis is implemented and supported but is not claimed as an evaluated result. The contribution is a reproducible, evidence-linked and token-bounded fusion workflow, an open artifact and verification harness, and an honest measurement of where each observability signal does and does not help.

**Keywords:** AIOps, root cause analysis, microservices, observability, distributed tracing, log parsing, Drain3, telemetry fusion, large language models, RCAEval.

---

# TABLE OF CONTENTS

> Page numbers will be assigned during typesetting. The section numbers below are the authoritative cross-references used in the text.

| Section | Title |
|---|---|
| | Abstract |
| | List of Figures |
| | List of Tables |
| | List of Abbreviations |
| **1** | **Introduction** |
| 1.1 | Background of the Study |
| 1.2 | Statement of the Problem |
| 1.3 | Research Gap |
| 1.4 | Research Aim and Objectives |
| 1.5 | Contributions of the Work |
| 1.6 | Organisation of the Report |
| **2** | **Literature Review** |
| 2.1 | Introduction and Review Scope |
| 2.2 | Literature Search and Selection |
| 2.3 | Theoretical and Conceptual Foundations |
| 2.4 | Log Parsing and Log-Based Diagnosis |
| 2.5 | Metric-Based Anomaly Detection |
| 2.6 | Distributed Tracing and Service Localisation |
| 2.7 | Multi-Signal Fusion and Root Cause Analysis |
| 2.8 | LLM-Assisted Diagnosis and Evidence Grounding |
| 2.9 | Comparative Analysis of Existing Studies |
| 2.10 | Synthesis and Positioning of ObservaSage |
| 2.11 | Chapter Summary |
| **3** | **ObservaSage: System Design and Proposed Approach** |
| 3.1 | Design Requirements and Principles |
| 3.2 | End-to-End Architecture and Two Ingestion Paths |
| 3.3 | Temporal Model and Data Representation |
| 3.4 | Log Evidence Extraction (LogSage-Compliant) |
| 3.5 | Metric Evidence Extraction and OOM Projection |
| 3.6 | Trace Evidence Extraction and Culprit Localisation |
| 3.7 | Multi-Signal Causal Fusion |
| 3.8 | Token-Budgeted, Anonymised Prompt Assembly |
| 3.9 | LLM Diagnosis and Deterministic Local Fallback |
| 3.10 | Evaluation Methodology |
| 3.11 | Persistence, API and Dashboard |
| 3.12 | Determinism, Complexity and Reproducibility |
| **4** | **Implementation and Results** |
| 4.1 | Implementation Environment and Module Map |
| 4.2 | Benchmark Dataset and Fault Taxonomy |
| 4.3 | Experimental Protocol |
| 4.4 | Overall Ablation Results |
| 4.5 | Per-Fault Analysis and Interpretation |
| 4.6 | Error-Bucket Analysis |
| 4.7 | Verification and Validation |
| 4.7.1 | Artifact Provenance Spot Check |
| 4.8 | Discussion: What the Results License |
| 4.9 | Limitations and Threats to Validity |
| 4.10 | Relation to Prior Work |
| **5** | **Conclusion and Future Work** |
| | References |
| | Appendix A — Fusion and Threshold Configuration |
| | Appendix B — Reproduction Protocol |

---

# LIST OF FIGURES

| Figure | Caption |
|---|---|
| Figure 1.1 | The three pillars of observability and the five edge cases in which logs alone are insufficient. |
| Figure 2.1 | Positioning of ObservaSage relative to log-based, metric-based, trace-based and LLM-based RCA research. |
| Figure 3.1 | End-to-end architecture of ObservaSage with its two ingestion paths and five processing stages. |
| Figure 3.2 | Baseline and incident time slicing at the injection timestamp. |
| Figure 3.3 | The LogSage-compatible log-evidence funnel. |
| Figure 3.4 | Span DAG reconstruction, self-duration computation and leaf-culprit localisation. |
| Figure 3.5 | Fusion, prompt assembly and diagnosis pipeline. |
| Figure 4.1 | Four-way ablation on 90 RE2-OB cases (Top@1 and Top@3). |
| Figure 4.2 | Per-fault Top@1 accuracy of the four configurations. |

# LIST OF TABLES

| Table | Caption |
|---|---|
| Table 2.1 | Comparative analysis of selected research studies. |
| Table 2.2 | Positioning of ObservaSage against representative RCA systems. |
| Table 3.1 | Core data model of a telemetry snapshot. |
| Table 3.2 | LogSage-compatible log-processing parameters. |
| Table 3.3 | Metric statistics, thresholds and alert rules. |
| Table 3.4 | Trace-analysis rules and their purpose. |
| Table 3.5 | Fusion weights, propagation factors and consensus multipliers. |
| Table 3.6 | Failure-category likelihood rules. |
| Table 3.7 | Prompt-budget allocation. |
| Table 4.1 | Composition of the RCAEval benchmark and the evaluated subset. |
| Table 4.2 | Overall four-way ablation results on RE2-OB. |
| Table 4.3 | Per-fault results in full-fusion mode. |
| Table 4.4 | Error-bucket distribution per configuration. |
| Table 4.5 | Verification checks and observed outcomes. |
| Table 4.6 | Limitations, evidence and planned mitigation. |

---

# LIST OF ABBREVIATIONS

| Abbreviation | Meaning |
|---|---|
| AIOps | Artificial Intelligence for IT Operations |
| API | Application Programming Interface |
| BPE | Byte-Pair Encoding |
| cAdvisor | Container Advisor (container resource telemetry) |
| CI/CD | Continuous Integration / Continuous Delivery |
| CPU | Central Processing Unit |
| CV | Coefficient of Variation |
| DAG | Directed Acyclic Graph |
| DFS | Depth-First Search |
| EC | Edge Case (EC-1 … EC-5 in this report) |
| F1 | F1-score |
| gRPC | Google Remote Procedure Call |
| HTTP | Hypertext Transfer Protocol |
| JSON | JavaScript Object Notation |
| LLM | Large Language Model |
| MAD | Median Absolute Deviation |
| ML | Machine Learning |
| MRR | Mean Reciprocal Rank |
| OLS | Ordinary Least Squares |
| OOM | Out of Memory |
| OTel | OpenTelemetry |
| p99 | 99th percentile |
| RCA | Root Cause Analysis |
| RCAEval | Root Cause Analysis Evaluation benchmark |
| RAG | Retrieval-Augmented Generation |
| RAM | Random Access Memory |
| REST | Representational State Transfer |
| SLO | Service-Level Objective |
| Top@k | Whether the ground truth appears in the first k candidates |
| VM | Virtual Machine |
| Z-score | Standardised deviation score |

---

# CHAPTER 1 — INTRODUCTION

## 1.1 Background of the Study

Modern software systems are commonly developed as distributed applications composed of multiple services. A microservice architecture divides application functionality into small services that communicate through network calls and can be deployed and scaled independently. This structure supports modular development and flexible deployment, but it also increases operational complexity. A user request may cross several service boundaries, use shared infrastructure such as databases or caches, and fail because of a component that is not the first component to report an error. Diagnosing incidents therefore requires evidence from multiple layers of the system.

Observability is the ability to infer the internal state of a system from the outputs it produces. In practice, **logs**, **metrics** and **distributed traces** are the three complementary telemetry pillars [1]. Logs provide discrete event messages and error context; metrics describe quantitative behaviour such as CPU utilisation, memory consumption and request latency; traces represent the path of a request through services using spans and parent–child relationships. Usman *et al.* identify these three data types as the most common observability pillars in container-based and edge microservice environments and emphasise the need to collect telemetry across the whole distributed environment [1].

```mermaid
flowchart LR
    subgraph P["Three observability pillars"]
        L["Logs<br/>event messages"]
        M["Metrics<br/>numeric time series"]
        T["Traces<br/>span call trees"]
    end
    P --> R["Root cause analysis<br/>localise + explain"]
    R --> E["EC-1 OOM<br/>EC-2 latency<br/>EC-3 cascade<br/>EC-4 silent corruption<br/>EC-5 infrastructure"]
```

**Figure 1.1 — The three pillars of observability and the five edge cases in which logs alone are insufficient.**

Root cause analysis (RCA) attempts to move beyond detecting that a system is unhealthy and identify the underlying component, event or condition responsible for the failure. Earlier approaches use statistical thresholds, anomaly detection, dependency graphs, causal inference and trace analysis. **MicroRCA**, for example, correlates application performance symptoms with resource utilisation and uses an attributed graph to localise performance issues in microservices [2]. Recent research increasingly combines telemetry sources and machine-learning methods because a single signal may not explain every failure mode [5], [6].

Large language models (LLMs) provide another direction for interpreting semi-structured operational evidence. They can summarise log fragments, connect evidence to a natural-language diagnosis and produce structured reports. **LogSage**, a 2025 framework for CI/CD failure diagnosis, demonstrates a pipeline that filters, expands and prunes logs before LLM-based diagnosis, then uses retrieval-augmented generation and tool calling for remediation [3]. Its reported results belong to LogSage and must not be attributed to ObservaSage.

ObservaSage extends this log-oriented approach by combining logs, metrics and traces inside a single, reproducible analysis pipeline [4]. The implementation supports a live OpenTelemetry demo environment for demonstration and fault injection, but the accuracy results reported in this document are obtained by deterministic replay of the **RCAEval** benchmark [12]. The framework targets failure categories in which logs alone are insufficient: container memory exhaustion, intermittent latency, cascading service failures, silent corruption and infrastructure-level disruption.

The project is relevant because operational incidents often produce incomplete or misleading evidence in any one telemetry source. A process killed by the operating system may stop writing logs; a timeout may produce similar application messages in successful and failed runs; and a downstream service may report a connection error even though the initiating fault occurred upstream. Correlating telemetry within a common time window and request context can provide a more complete explanation than isolated analysis.

## 1.2 Statement of the Problem

In a distributed microservice application, failures may propagate across service boundaries and generate large volumes of heterogeneous telemetry. Engineers often inspect application logs, resource metrics and distributed traces separately, then manually correlate timestamps, service names and request paths. This process is time-consuming and may produce incomplete diagnoses when the initiating event is not explicitly recorded in application logs.

The problem is particularly visible in five categories:

1. **Out-of-memory or resource exhaustion (EC-1):** a process may be terminated by the kernel before writing a useful error message.
2. **Intermittent latency or timeout (EC-2):** requests may still return success, so logs resemble healthy executions.
3. **Cascading service failure (EC-3):** downstream errors obscure the originally faulty service.
4. **Silent corruption (EC-4):** a process exits successfully but produces incorrect output.
5. **Infrastructure drift or network partition (EC-5):** connection and DNS failures are not adequately represented in application logs.

Therefore, the problem addressed by this project is the lack of a unified, evidence-based diagnostic workflow that (i) correlates application logs, resource metrics and distributed traces from the same incident window, (ii) identifies the most likely root-cause service in a ranked and interpretable form, and (iii) does so within a strict prompt budget so that an LLM can reason over concise evidence rather than raw telemetry. The work must also establish **whether combining the three signals improves diagnostic performance over logs-only and two-signal configurations**.

## 1.3 Research Gap

Prior work has made progress in log anomaly detection, metric-based diagnosis, trace-based localisation and LLM-assisted incident analysis. However, the literature indicates several continuing limitations.

First, log-only approaches can miss failures whose causes are visible primarily in resource behaviour or request paths. This is not a marginal effect: in the present study, logs-only localisation on the RE2-OB benchmark reaches only 10.00 % Top@1, and CPU and socket faults are never localised correctly from logs alone.

Second, metric-based methods may identify abnormal services or indicators without explaining the causal request path. They can detect that a container is stressed but not which downstream operation propagates the resulting latency.

Third, trace-based methods can localise slow or failing spans but may not capture infrastructure conditions such as memory pressure or CPU throttling, and they are sensitive to sampling completeness and service-name normalisation.

Fourth, many systems evaluate one telemetry modality or a limited set of failure types, making it difficult to establish whether a multi-signal approach generalises across heterogeneous incidents. Recent benchmarks such as **RCAEval** address part of this problem by providing reproducible multi-modal datasets [12], while **MRCA** demonstrates metric-level multi-modal diagnosis [11].

Fifth, LLM-based diagnosis can generate plausible but unsupported explanations unless the prompt is grounded in concise evidence and the output is checked against the original telemetry. Work on LLM-based RCA and remediation highlights the promise of tool-augmented diagnosis while also identifying reliability and hallucination concerns [7]–[10].

The project-specific gap is therefore the need for a **lightweight, reproducible fusion workflow** that (i) aligns logs, metrics and traces from the same failure window, (ii) uses each signal for the type of evidence it can actually provide, (iii) compresses that evidence into a strictly bounded, anonymised prompt, and (iv) reports its performance against single-signal and two-signal baselines without attributing LLM reasoning that did not take place.

The gap is treated as a research motivation to be tested, not as a claim that no prior multi-modal RCA system exists. MRCA and RCAEval already address multi-modal microservice diagnosis and provide important comparison points [11], [12].

## 1.4 Research Aim and Objectives

**Aim:** To design, implement and evaluate a multi-signal AI-assisted root cause analysis framework that correlates logs, metrics and distributed traces to identify likely failure causes in containerised microservice and CI/CD environments.

The objectives below are stated with their completion status at the time of this review.

| ID | Objective | Status |
|---|---|---|
| **O1** | Establish a reproducible telemetry environment using Docker Compose and the OpenTelemetry demo, and support deterministic replay of the RCAEval benchmark so that healthy and fault-injected executions can be collected and re-analysed. | **Achieved.** Two ingestion paths share one schema: live Docker/Prometheus/Jaeger collection and RCAEval parquet replay. |
| **O2** | Implement a LogSage-faithful log-analysis baseline using Drain3 templates from successful runs, keyword filtering, asymmetric context expansion and token-aware pruning. | **Achieved.** `x = 3`, `m = 3`, `n = 7`, twelve keywords, novelty detection, probe filtering and a 1,500-token log cap are implemented. |
| **O3** | Analyse Prometheus-style metrics against healthy baselines using statistical deviation, threshold and trend indicators, and analyse Jaeger-style traces using span relationships and error/latency context. | **Achieved.** z/robust-z scores, adaptive thresholds, OOM slope and TimeToOOM; span DAG, self-duration, timeout inversion, p99 bottleneck and leaf-culprit localisation. |
| **O4** | Design a fusion mechanism that combines the evidence from logs, metrics and traces and generates a structured root-cause report using an LLM. | **Achieved.** Deterministic fusion, category and confidence estimation, anonymised < 2,500-token prompt, Gemini structured output and a deterministic local fallback. |
| **O5** | Evaluate the framework against logs-only, logs + metrics and logs + traces configurations using Top@1, Top@3, MRR, fault-category accuracy and analysis latency. | **Achieved for 90 RE2-OB cases.** Top@1/Top@3/MRR and category accuracy are reported; end-to-end latency is recorded per stage in every artifact, but is not yet reported as a comparative benchmark. |

## 1.5 Contributions of the Work

1. **A LogSage-faithful but extended preprocessing stage.** The log pipeline retains the paper's Drain3 template mining, three-run baseline, twelve keywords and asymmetric `m = 3`/`n = 7` expansion, while adding health-probe suppression, multi-line stack-trace continuation and overlap merging.
2. **A deterministic multi-signal fusion engine.** Evidence from three independent localisers is converted into per-service scores, propagated along the service call graph, and combined with a cross-modal consensus multiplier. The fusion arithmetic is reproducible and auditable from stored artifacts.
3. **A bounded, anonymised evidence prompt.** The prompt budget is computed with `tiktoken` (`cl100k_base`), the incident identifier is replaced by `INC-<SHA-256 prefix>` to prevent dataset-name leakage, and the complete request remains under 2,500 BPE tokens.
4. **A reproducible four-way ablation on a public benchmark.** Logs-only, logs + metrics, logs + traces and full fusion are compared on 90 tri-modal RE2-OB cases with Top@1, Top@3, MRR and category accuracy.
5. **An open artifact and verification harness.** Every case/mode produces a JSON artifact containing the localised evidence, fusion scores, token breakdown, report and evaluation record; a verifier recomputes invariants such as DAG integrity, z-score reproducibility and prompt token accounting.
6. **A diagnostic interface.** A FastAPI backend, WebSocket stage stream, PostgreSQL persistence layer and single-page dashboard expose case comparison, call-graph inspection and prompt/evidence inspection.

## 1.6 Organisation of the Report

Chapter 1 introduces the domain, problem statement, research gap, aim and objectives. Chapter 2 reviews research on observability, log anomaly detection, metric-based diagnosis, distributed tracing, multi-modal RCA and LLM-assisted incident analysis, and positions ObservaSage against that work. Chapter 3 specifies the implemented system and its algorithms in detail, including the exact fusion, scoring and prompt-budget equations. Chapter 4 reports the benchmark protocol, the four-way ablation, verification evidence, and the limitations that constrain the claims. Chapter 5 concludes and states the future work. References follow IEEE numbered style.

---

# CHAPTER 2 — LITERATURE REVIEW

## 2.1 Introduction and Review Scope

This chapter reviews research relevant to multi-signal root cause analysis in microservice and cloud-native systems. The review is organised around seven themes: (i) observability and telemetry collection; (ii) log parsing and log anomaly detection; (iii) metric-based anomaly detection and diagnosis; (iv) distributed tracing and service-level localisation; (v) multi-modal RCA and causal graphs; (vi) LLM-assisted diagnosis, retrieval and remediation; and (vii) benchmarks and evaluation methodology. These themes map directly to the project objectives: telemetry collection (O1), log analysis (O2), metric and trace processing (O3), evidence fusion (O4) and comparative evaluation (O5).

The scope includes foundational methods that remain relevant to current systems and recent work published mainly between 2022 and 2026. Older studies are retained where they introduce widely used techniques such as deep log-sequence modelling, Drain log parsing or early microservice RCA. The review does not attempt to cover all AIOps research, general software defect prediction or unrelated LLM applications.

## 2.2 Literature Search and Selection

A targeted narrative literature search was conducted for this review. Search concepts included “microservice root cause analysis”, “multi-modal telemetry RCA”, “logs metrics traces observability”, “distributed tracing anomaly detection”, “log anomaly detection deep learning”, “LLM log analysis”, “LLM incident diagnosis”, “CI/CD failure diagnosis” and “AIOps survey”. Sources were located through scholarly publisher and conference pages, including IEEE Xplore, ACM Digital Library, SpringerLink, ScienceDirect, IJCAI proceedings, arXiv and conference proceedings pages.

The search window emphasised 2022–2026 for recent developments, while foundational papers from 2017–2021 were retained when directly relevant to methods used by the project. Studies were included when they addressed one or more of the following: log parsing or anomaly detection; metric or trace analysis; microservice fault localisation; telemetry fusion; LLM-based diagnosis or remediation; or benchmarks for RCA evaluation. Studies were excluded when their subject was unrelated to operational telemetry or when the available bibliographic record was insufficient to identify the work reliably.

This is a focused narrative review, not a systematic review or meta-analysis. No claim is made that every eligible publication was retrieved. Foundational studies are included alongside recent publications because they define methods that current work builds upon.

## 2.3 Theoretical and Conceptual Foundations

### 2.3.1 The three pillars of observability

Observability is commonly described through logs, metrics and traces [1]. Logs are discrete, high-cardinality textual events. Metrics are low-cardinality numeric time series sampled at fixed intervals. Traces are causal records of request execution: a trace is a tree (or, in the presence of `FOLLOWS_FROM` links, a DAG) of spans, and each span records a service, an operation, a duration and a parent reference. The three signals differ in cost, retention and explanatory power. Logs explain *what happened*; metrics explain *how much* and *how fast*; traces explain *where in the request path*.

### 2.3.2 Root cause analysis as localisation and explanation

RCA has two separable outputs: **localisation** (which service, instance or component is responsible) and **explanation** (why it failed and what to do). Most quantitative work evaluates localisation; LLM-based work often evaluates explanation quality. ObservaSage treats localisation as the primary measurable task and explanation as a structured, evidence-linked report. This separation is deliberate: it prevents a fluent natural-language diagnosis from being mistaken for a correct root cause.

### 2.3.3 The five edge cases

The project taxonomy defines five edge cases in which logs are expected to be insufficient:

| Code | Failure class | Why logs alone fail | Signal expected to compensate |
|---|---|---|---|
| **EC-1** | OOM / resource exhaustion | Process is killed before it writes a diagnostic line | Memory slope, cgroup limit, TimeToOOM |
| **EC-2** | Flaky / intermittent latency | Requests may still succeed; logs look normal | Latency z-score, adaptive threshold, trace p99 self-duration |
| **EC-3** | Cascading service crash | Callers flood logs with downstream timeout errors | Span DAG depth, timeout inversion, leaf-culprit DFS |
| **EC-4** | Silent data corruption | No error keyword and no crash | Absence of expected signals, novel-template shifts, output checks |
| **EC-5** | Infrastructure drift / network partition | Application logs report vague connection failures | Socket/network metrics, trace boundary errors, connection-refused patterns |

The taxonomy is not claimed to be exhaustive. It is a design hypothesis that motivates the additional signals and structures the evaluation by fault type.

## 2.4 Log Parsing and Log-Based Diagnosis

System logs are semi-structured: messages often contain a stable template and variable values such as timestamps, identifiers or numeric measurements. Log parsing attempts to identify these templates so that repetitive normal messages can be distinguished from unusual events.

**Drain** uses a fixed-depth parse tree to cluster log messages online and is a foundational approach for template extraction [13]. **DeepLog** models normal log-event sequences using a deep learning approach and detects deviations from learned patterns [14]. **LogAnomaly** extends log analysis by modelling sequential and quantitative anomalies and by representing semantic information in log templates [15]. **Robust log-based anomaly detection** addresses unstable log formats and changing templates [16]. Subsequent studies examine parser-independent detection, semi-supervised learning, transformer-based approaches and LLM-assisted parsing [17]–[26].

The **LogSage** paper is the direct base of this project [3]. It describes a preprocessing pipeline that combines success-log template differences, keyword filtering, log-tail prioritisation, contextual expansion and token-aware pruning before LLM diagnosis. The ObservaSage implementation preserves these elements and documents its deviations: a health-probe filter and a dynamic stack-trace extension are added, and the baseline in replay mode is the pre-injection window of the same case rather than three separate historical runs.

The literature also warns that log parsing is not a solved problem. **Le and Zhang** show that deep learning for log-based anomaly detection is sensitive to parsing quality and evaluation setup [19], and later propose parsing-free detection [20]. **LogChunks** provides a build-log dataset that exposes the heterogeneity of CI logs [32]. Work on proactive incident remediation [33], semi-supervised detection with probabilistic label estimation [34], AIOps in the LLM era [35], data-efficient detection on unseen unstable logs [36] and log-based detection with LLMs [37] reinforces the same point: the value of a log stage depends on how its evidence is selected and used. These findings motivate the project's decision to keep the log stage faithful to LogSage rather than replacing it with an arbitrary heuristic, and to report logs-only performance as a baseline rather than as a solved component.

## 2.5 Metric-Based Anomaly Detection

Metrics provide numerical evidence about system behaviour. A healthy baseline can be constructed from successful executions by estimating the mean and standard deviation of resource or performance measurements. A standardised deviation score (z-score) can then identify observations that differ substantially from the baseline. Threshold rules are useful when domain constraints are known, for example when memory usage approaches a container limit. Trend analysis can reveal a rising resource level before a process is terminated.

Metric-based RCA studies use correlation, dependency graphs, anomaly propagation and causal reasoning to rank candidate services or indicators. **MicroRCA** correlates application symptoms with resource utilisation using an attributed graph [2]. More recent methods use metric relationships together with logs and traces to provide finer-grained localisation [11], [38].

Two statistical issues recur in practice and are addressed explicitly in ObservaSage:

1. **Near-zero variance.** A flat baseline makes any z-score explode. The implementation therefore treats baselines with no measurable dispersion as undefined, scores the relative change on a bounded scale instead, floors MAD relative to the standard deviation, and clamps all z-like scores to a sanity bound.
2. **Noise-dependent thresholds.** A fixed 3σ threshold produces false positives on noisy metrics and misses genuine anomalies on stable ones. The implementation scales the threshold with the baseline coefficient of variation within `[2.5, 5.0]`.

## 2.6 Distributed Tracing and Service Localisation

Distributed tracing records the path of a request across multiple services. A span represents an operation, and parent–child relationships describe how one operation invokes another. Trace analysis can identify latency bottlenecks, failed spans and service dependencies. Unlike application logs, traces can show where an error occurred in a request path even when several downstream services report similar symptoms. However, trace collection and storage can be expensive at scale, and incomplete sampling may hide relevant evidence [1].

Two trace-specific techniques are relevant. First, **exclusive or self-duration** (`span duration − sum of child durations`) separates time spent in a service from time spent waiting for its callees. Second, **leaf-culprit analysis** walks to the deepest failing or anomalous span, on the hypothesis that upstream errors are often propagated symptoms. The second technique is a heuristic: the deepest anomalous span is not guaranteed to be the true cause, especially when a parent is itself resource-saturated. ObservaSage therefore combines leaf evidence with metric and log evidence rather than relying on the trace alone. Recent work on traces combined with profiling metrics supports this complementary view [38], [39].

## 2.7 Multi-Signal Fusion and Root Cause Analysis

Multi-signal RCA seeks to combine evidence distributed across different telemetry sources. A typical conceptual workflow first detects anomalous signals, then identifies affected services, constructs service or metric dependency relationships, and ranks candidate root causes. Graph-based models represent dependencies and propagation paths, while statistical or machine-learning methods estimate anomaly severity and temporal relationships.

**MRCA** combines traces and logs to rank abnormal services and localise metric-level causes [11]. **RCAEval** provides multiple datasets and reproducible baselines for evaluating microservice RCA using telemetry data [12]. These systems establish that multi-modal evidence is useful, but they do not remove the need for lightweight, inspectable fusion rules that can be audited case by case.

The ObservaSage fusion stage follows the same broad principle but is deliberately simple and deterministic: logs provide event-level context, metrics provide resource and performance evidence, traces provide request-path evidence, and a weighted scoring rule with topological dampening produces a ranked list. The design trades learned fusion capacity for reproducibility and explainability. This is a defensible choice for an academic prototype, but it is also a limitation: the weights are engineering choices, not learned parameters.

## 2.8 LLM-Assisted Diagnosis and Evidence Grounding

LLMs can translate heterogeneous diagnostic evidence into human-readable explanations and structured outputs. Their usefulness depends on input quality, context selection, prompt design and grounding. LogSage uses filtered and expanded log blocks for RCA and a separate retrieval and tool-calling stage for remediation [3]. Other work investigates LLM agents for RCA, cloud incident diagnosis, remediation recommendation and self-healing systems [7]–[10], [27]–[31].

An important limitation is that LLMs can produce fluent but unsupported diagnoses. For an operational RCA system, generated explanations should identify the evidence used, distinguish observed facts from inferred causes, include uncertainty where appropriate, and avoid executing potentially disruptive remediation without validation or human approval [28], [29].

ObservaSage addresses grounding in four ways: (i) the model receives a compact evidence packet rather than raw telemetry; (ii) the output is constrained by a Pydantic schema; (iii) the incident identifier is anonymised so the dataset name cannot leak the answer; and (iv) the system can run entirely without an LLM, in which case the report is generated deterministically from fusion output and the engine type is recorded as `TELEMETRY_RAG_LOCAL`. This last property is essential for reproducible evaluation: it separates the accuracy of the localisers from the behaviour of a stochastic model.

## 2.9 Comparative Analysis of Existing Studies

Table 2.1 compares representative studies. The methods, contexts and reported outcomes differ; the table is a qualitative comparison and does not treat performance values from different datasets as directly comparable.

**Table 2.1 — Comparative analysis of selected research studies.**

| Ref. / Study | Method / approach | Data / context | Key finding | Limitation / gap |
|---|---|---|---|---|
| [2] MicroRCA (2020) | Attributed graph; correlation of application symptoms and resource utilisation | Microservice benchmark on Kubernetes with injected anomalies | Reported high precision and mean average precision for localisation | Performance/resource-oriented; no LLM report or three-signal prompt workflow |
| [3] LogSage (2025) | LLM-based log filtering, expansion and pruning; RAG and tool calling | Industrial CI/CD failure logs | Shows that compact, curated log context supports diagnosis and remediation | Logs only; does not use metrics or traces |
| [13] Drain (2017) | Fixed-depth online log parse tree | System logs | Foundational template extraction | Parsing only; no diagnosis |
| [14] DeepLog (2017) | Deep learning over log-event sequences | System logs | Learns normal sequences and detects deviations | Log-centric; no metrics or traces |
| [15] LogAnomaly (2019) | Template2Vec and LSTM sequence/quantitative modelling | HDFS and BGL logs | Models sequential and quantitative anomalies | Requires log evidence; not cross-signal |
| [16] Robust log anomaly (2019) | Attention-based Bi-LSTM for unstable logs | Unstable system logs | Addresses template drift | Detection only; no causal fusion |
| [17] UniLoc (2023) | Unified fault localisation for CI failures | CI failure logs | Localises CI failure causes | CI-specific; not microservice traces/metrics |
| [11] MRCA (2024) | Multi-modal telemetry and causal graph for metric-level RCA | Two microservice benchmarks | Combines traces and logs to rank abnormal services | Comparison depends on benchmark, metrics and fault types |
| [12] RCAEval (2025) | Benchmark with datasets and reproducible baselines | Three microservice systems; hundreds of cases | Supports coarse- and fine-grained RCA evaluation | Benchmark results depend on dataset coverage and ground truth |
| [9] GPT-4 cloud incidents (2024) | In-context learning with GPT-4 | Cloud incidents | Studies automated root-cause explanation from incident context | Quality depends on incident context and evidence |
| [22] LogPrompt (2024) | Prompt engineering for zero-shot log analysis | Log analysis tasks | Interpretable prompt-based log analysis | Sensitive to context selection and long inputs |
| [24] Configuration-error localisation (2024) | Two-stage LLM strategy using logs | Configuration errors | Localises configuration errors from logs | Scope limited to configuration errors |
| [27] LLM auto-remediation (2024) | LLM-assisted microservice remediation | Microservice applications | Evaluates LLM remediation potential | Remediation success is distinct from diagnosis accuracy |
| [38] ServiceAnomaly (2024) | Distributed traces with profiling metrics | Microservice performance anomalies | Shows value of combining trace and profiling data | Does not provide a complete log–metric–trace plus LLM pipeline |
| [5] Microservice RCA survey (2026) | Survey of anomaly detection and root-cause identification | 117 studies, 2012–2025 | Classifies collection, detection, diagnosis and evaluation | Identifies persistent issues in scalability, explainability and real-time use |
| [6] Failure-diagnosis survey (2026) | Comprehensive survey and analysis | Microservice failure diagnosis | Reviews service-, instance- and component-level methods | Specific methods must still be validated on a target environment |

**Table 2.2 — Positioning of ObservaSage against representative RCA systems.**

| Capability | MicroRCA [2] | MRCA [11] | LogSage [3] | RCAEval [12] | **ObservaSage** |
|---|:---:|:---:|:---:|:---:|:---:|
| Log evidence | — | ✓ | ✓ | ✓ (dataset) | ✓ |
| Metric evidence | ✓ | ✓ | — | ✓ (dataset) | ✓ |
| Trace evidence | ✓ | ✓ | — | ✓ (dataset) | ✓ |
| Explicit call-graph propagation | ✓ | ✓ | — | — | ✓ |
| Token-bounded LLM prompt | — | — | ✓ | — | ✓ |
| Anonymised incident identifier | — | — | — | — | ✓ |
| Deterministic no-LLM fallback | — | — | — | — | ✓ |
| Public multi-modal benchmark | — | — | — | ✓ | ✓ |
| Four-way ablation | — | — | — | partial | ✓ |

## 2.10 Synthesis and Positioning of ObservaSage

The reviewed studies indicate that log analysis is effective for identifying unusual event sequences and error messages, but log-only evidence may be inadequate when failures are silent or when the process terminates before writing a useful message. Metric-based methods provide resource and performance context, while trace-based methods reveal request paths and service dependencies. Multi-modal approaches such as MRCA demonstrate the value of combining telemetry sources, and RCAEval provides a foundation for reproducible evaluation [11], [12].

```mermaid
flowchart TB
    L["Log-based diagnosis<br/>Drain · DeepLog · LogAnomaly · LogSage"]
    M["Metric-based diagnosis<br/>z-score · MAD · slope · MicroRCA"]
    T["Trace-based diagnosis<br/>DAG · self-duration · leaf culprit"]
    F["Multi-modal fusion<br/>MRCA · RCAEval"]
    A["LLM-assisted diagnosis<br/>RCAgent · GPT-4 incidents · LogSage"]
    O["ObservaSage<br/>LogSage-faithful logs + metrics + traces<br/>deterministic fusion + bounded prompt"]

    L --> O
    M --> O
    T --> O
    F --> O
    A --> O
```

**Figure 2.1 — Positioning of ObservaSage relative to log-based, metric-based, trace-based, multi-modal and LLM-based RCA research.**

LLM-based approaches can convert evidence into readable diagnostic reports and can support remediation workflows, but their reliability depends on the quality and traceability of the supplied evidence [3], [7]–[10]. ObservaSage's contribution is therefore not simply to apply an LLM to logs. It is to:

1. correlate three signals from a shared execution window,
2. use deterministic localisation rules that can be audited,
3. provide an evidence-linked diagnosis under a strict token budget, and
4. measure the benefit of each signal on a public benchmark.

The reported results in Chapter 4 support the first three points and partially support the fourth: the fusion configuration improves localisation substantially over single-signal baselines, while fault-category inference remains weak. The next phase should extend the evaluation to the remaining RCAEval suites and to live LLM inference.

## 2.11 Chapter Summary

This chapter reviewed the concepts and research methods relevant to ObservaSage. Logs provide textual event evidence, metrics describe quantitative system behaviour, and distributed traces represent request execution across services. Research has developed separate methods for log anomaly detection, resource-based diagnosis and trace localisation, while recent multi-modal work combines telemetry sources to improve fault localisation. LLMs can support structured explanations and remediation guidance, but their outputs must remain grounded in verifiable evidence.

The comparison identifies a project-relevant research direction: a reproducible workflow that aligns logs, metrics and traces for the same incident, analyses each signal with an appropriate method, fuses the evidence, and produces a structured diagnosis. Chapters 3 and 4 present that workflow and its measured behaviour.

---

# CHAPTER 3 — OBSERVASAGE: SYSTEM DESIGN AND PROPOSED APPROACH

## 3.1 Design Requirements and Principles

The design is governed by six requirements derived from the problem statement.

| ID | Requirement | Design response |
|---|---|---|
| **R1** | Preserve LogSage fidelity | Drain3, `x = 3` success runs, twelve keywords, `m = 3` / `n = 7`, novelty diff |
| **R2** | Never diagnose from logs alone when other signals exist | Three independent localisers; mode-controlled ablation; weighted fusion |
| **R3** | Keep the diagnostic prompt below 2,500 tokens | Exact BPE accounting, elastic section pools, deterministic truncation |
| **R4** | Prevent answer leakage | Opaque `INC-<SHA-256 prefix>` identifier; no ground truth or case ID in prompt |
| **R5** | Be reproducible without an LLM | Deterministic local Telemetry-RAG report; artifacts record `engine_type` |
| **R6** | Make every claim auditable | Stored evidence, scores, prompt preview, token breakdown and evaluation record per case |

## 3.2 End-to-End Architecture and Two Ingestion Paths

ObservaSage separates **ingestion** from **analysis**. Two ingestion paths produce the same typed snapshot, so the analysis code is shared and independently testable.

```mermaid
flowchart TD
    subgraph A["Path A — Benchmark replay"]
        A1["RCAEval case folder<br/>logs.parquet · metrics.parquet<br/>traces.parquet · inject_time.txt"]
        A2["RCAEvalAdapter<br/>column detection · timestamp normalisation<br/>baseline/incident slicing · whole-trace sampling"]
        A1 --> A2
    end

    subgraph B["Path B — Live stack"]
        B1["Docker logs<br/>Prometheus HTTP<br/>Jaeger HTTP"]
        B2["collect_telemetry.py<br/>Docker SDK · PromQL · Jaeger REST"]
        B1 --> B2
    end

    A2 --> S[("TelemetrySnapshot<br/>Pydantic v2<br/>baseline + incident + 5 s buckets")]
    B2 --> S

    S --> L["LogSageProcessor<br/>Drain3 diff · keywords<br/>m=3 / n=7 · 1,500-token cap"]
    S --> M["MetricsProcessor<br/>z / robust z · adaptive τ<br/>slope · TimeToOOM"]
    S --> T["TraceProcessor<br/>DAG · self-duration<br/>timeout inversion · leaf DFS"]

    L --> F["FusionEngine<br/>weighted score · topology<br/>consensus · category · confidence"]
    M --> F
    T --> F

    F --> P["Prompt assembler<br/>anonymised ID · BPE budget"]
    P --> D{"Diagnosis"}
    D -->|API key present| G["Gemini 2.5 Flash<br/>schema-constrained JSON"]
    D -->|offline / --no-llm| R["Deterministic local<br/>Telemetry-RAG report"]

    G --> O["RCAReport + artifact + evaluation"]
    R --> O
    O --> DB[("PostgreSQL / CSV")]
    O --> UI["FastAPI + WebSocket dashboard"]
```

**Figure 3.1 — End-to-end architecture of ObservaSage with its two ingestion paths and five processing stages.**

### 3.2.1 Path A — deterministic benchmark replay

Path A reads an RCAEval case directory containing `logs.parquet`, `metrics.parquet`, `traces.parquet` and `inject_time.txt`. The adapter detects column names dynamically, normalises timestamps expressed in seconds, milliseconds, microseconds, nanoseconds or ISO-8601, splits the data at the injection time, and samples **whole traces** rather than individual spans. Whole-trace sampling is essential: sampling spans independently breaks parent references and produces orphaned subtrees, which would corrupt depth and self-duration calculations.

### 3.2.2 Path B — live demonstration stack

Path B runs a fifteen-container OpenTelemetry demo (Astronomy Shop) [40] with cAdvisor, Prometheus [41], Jaeger [42], an OpenTelemetry collector, flagd and Redis, plus the application services. `run_pipeline.py` exercises the shop, `inject_fault.py` injects container-level faults (OOM, CPU throttling, crash, network partition, feature-flag changes), and `collect_telemetry.py` pulls container logs through the Docker SDK, resource metrics through PromQL over HTTP, and traces through the Jaeger REST API. Every external request uses an explicit timeout.

Path B is used for demonstration and for generating new failure scenarios. It is **not** the source of the accuracy figures in Chapter 4, because live collection depends on scrape timing, container naming and Jaeger sampling. Reported accuracy uses Path A, which is deterministic and replayable.

## 3.3 Temporal Model and Data Representation

### 3.3.1 Baseline and incident windows

For an injection timestamp `T_inj`, the adapter produces:

- **Baseline:** `[T_inj − 600 s, T_inj)` — strictly before the fault, used to estimate normal behaviour;
- **Incident:** `[T_inj, T_inj + 300 s]` — the active failure window.

The strict inequality on the baseline boundary prevents post-injection leakage into the healthy reference. Both windows are retained in the snapshot so that a metric, log or trace processor can choose its own comparison strategy.

```mermaid
flowchart LR
    A["T_inj − 600 s"] --> B["T_inj"]
    B --> C["T_inj + 300 s"]
    B -.->|"baseline: healthy reference"| A
    B -.->|"incident: failure window"| C
```

**Figure 3.2 — Baseline and incident time slicing at the injection timestamp.**

### 3.3.2 Snapshot data model

**Table 3.1 — Core data model of a telemetry snapshot.**

| Object | Key fields | Purpose |
|---|---|---|
| `TelemetrySnapshot` | `run_id`, `scenario`, `baseline`, `telemetry`, `time_buckets` | One case, both windows, typed |
| `LogEntry` | `timestamp`, `service`, `message`, `level` | Raw log line |
| `MetricSeries` | `metric_name`, `query`, `data[{timestamp, value}]` | One time series |
| `Trace` | `trace_id`, `spans[]` | One request |
| `TraceSpan` | `span_id`, `parent_span_id`, `service`, `operation`, `duration_ms`, `status_code`, `tags`, `logs` | One operation |
| `LogEvidence` | `per_service{service: LogSnippet[]}`, `novel_template_count` | Localised log context |
| `MetricEvidence` | `alerts[]`, `has_oom_alert`, `has_latency_anomaly`, `total_metrics_evaluated` | Localised metric anomalies |
| `TraceEvidence` | `culprit_service`, `culprit_span`, `dependency_graph`, `latency_bottlenecks`, `error_spans_count` | Localised trace evidence |
| `RCAReport` | `root_cause_service`, `culprit_services[]`, `failure_category`, `confidence_score`, `evidence_triangulation`, `remediation_steps` | Structured diagnosis |
| `CaseAnalysisArtifact` | snapshot metadata, evidence, fusion, prompt, report, evaluation | Auditable per-case record |

Time-bucket summaries align all three signals on a five-second grid so that a metric spike, a log burst and a trace slowdown can be visually and programmatically compared.

## 3.4 Log Evidence Extraction (LogSage-Compliant)

Log retrieval is not full-text search. It is a four-filter funnel that converts raw incident logs into a small set of evidence snippets.

```mermaid
flowchart TD
    A["All incident log lines"] --> B["Drain3 template classification"]
    B --> C{"Novel template OR<br/>LogSage keyword?"}
    C -->|no| X["Discard"]
    C -->|yes| D["Expand m = 3 before / n = 7 after"]
    D --> E["Probe filter + stack-trace extension"]
    E --> F["Merge overlapping windows"]
    F --> G["Per-service snippets<br/>≤ 1,500 tokens"]
    G --> H["LogEvidence"]
```

**Figure 3.3 — The LogSage-compatible log-evidence funnel.**

### 3.4.1 Drain3 configuration

Templates are mined with Drain3 [43] using the configuration in Table 3.2. Masking replaces IP addresses, UUIDs, timestamps and numeric runs with placeholders so that request identifiers and latencies do not fragment templates.

**Table 3.2 — LogSage-compatible log-processing parameters.**

| Parameter | Value | Meaning |
|---|---|---|
| `sim_th` | 0.4 | Drain similarity threshold |
| `depth` | 4 | Parse-tree depth |
| `max_children` | 100 | Maximum children per node |
| `max_clusters` | 1024 | Maximum templates retained |
| `extra_delimiters` | `_ : = , [ ]` | Additional token separators |
| Masking | `<IP>`, `<UUID>`, `<TIMESTAMP>`, `<NUM>` | Erases variable content |
| Baseline runs `x` | 3 | Recent successful runs (live mode) |
| Context before `m` | 3 lines | Preceding context |
| Context after `n` | 7 lines | Following context (stack traces) |
| Keyword list | 12 LogSage terms | High-recall error filter |
| Log token cap | 1,500 tokens | Per-case log evidence budget |

### 3.4.2 Baseline training and novelty

In live mode, the miner loads a cached baseline template set if available; otherwise it selects the three most recent successful telemetry runs, mines their lines, and stores the resulting templates. In replay mode, it trains on the same case's pre-injection log slice. The replay baseline controls for workload and application version, but it is in-sample baseline calibration and should be read as such.

For an incident line `l`, let `τ(l)` be the mined template. The set of novel templates for service `s` is

```text
N_s = { τ(l) : l ∈ L_s^inc } \ T_base
```

where `T_base` is the frozen healthy template set. Novelty is determined against the frozen set, not against the mutating miner, so an unseen template is consistently flagged as novel across all its occurrences. The processor deduplicates by template string before counting.

### 3.4.3 Keyword filtering

The filter uses the twelve LogSage keywords: `fatal`, `fail`, `panic`, `error`, `exit`, `kill`, `no such file`, `err:`, `err!`, `failures:`, `exception` and `cannot`. Matching is case-insensitive substring matching. The filter is intentionally high-recall and low-precision; for example, a line containing “No errors detected” matches `error`. The LLM, when present, is expected to disambiguate; in local mode, the ranking rules do.

### 3.4.4 Asymmetric context and probe suppression

Each retained line is expanded by `m = 3` preceding and `n = 7` following lines. Two refinements are applied:

1. **Probe suppression:** lines containing `/healthz`, `/ready`, `/live`, `kube-probe`, `health check 200`, `prometheus scraper` or `/metrics` are skipped so that they do not displace stack traces.
2. **Stack-trace continuation:** if the lines immediately after the window resemble a stack trace (`at ...`, `Caused by:`, `Traceback`, `goroutine`), collection continues up to `n + 15 = 22` lines.

These refinements are a documented deviation from a strict fixed-window reading of LogSage. They improve snippet quality but must be disclosed in any fidelity claim.

### 3.4.5 Window merging and service ordering

For every candidate index, a window `[idx − 3, idx + 7]` is created. Overlapping or adjacent windows are merged, and each merged window produces one `LogSnippet` anchored at its first keyword-bearing line. Consecutive error lines therefore produce one snippet rather than dozens, which keeps `len(snippets)` from being proportional to error volume and protects the token budget. Services are ranked by `(snippet count, novel template count)` and included until the 1,500-token cap is reached. The final service may be truncated if at least 100 tokens remain.

### 3.4.6 Why a CPU case can produce no log evidence

On the reference case `re2ob_checkoutservice_cpu_1`, the incident window contains tens of thousands of lines across ten services, yet the log stage produces **zero snippets and zero novel templates**. CPU stress raises latency but does not introduce a new error keyword or a new template. This is not a bug; it is the motivating observation behind multi-signal RCA. It also means that “logs were evaluated” can legitimately mean “logs produced no evidence.”

## 3.5 Metric Evidence Extraction and OOM Projection

### 3.5.1 Baselines and statistics

For each metric series, the processor looks up baseline statistics by metric name. If the adapter supplied a baseline series, it uses it; otherwise it treats the first 30 % of the incident window as an in-sample baseline. For baseline values `x_1 … x_n`:

```text
μ = (1/n) Σ x_i
σ = sqrt( Σ (x_i − μ)² / (n − 1) )
median = middle value
MAD = median( |x_i − median| )
```

The sample standard deviation is used for parametric scoring; median and MAD are used for robust scoring on skewed or noisy series.

### 3.5.2 Peak divergence and bounded scores

The alert reports the incident point farthest from the baseline mean:

```text
x_peak = argmax_x |x − μ|
z = (x_peak − μ) / σ
r = 0.6745 · (x_peak − median) / MAD_eff
```

The factor `0.6745` is the normal-consistency constant for MAD. Two guards prevent degenerate inputs from producing meaningless scores:

1. **Zero-dispersion handling.** If both `σ` and `MAD` are effectively zero, the z-score is undefined. The processor instead scores the relative change on a bounded scale, so a change from 4 to 6 cannot fabricate a `z = +5000` critical alert.
2. **Robust-score flooring and clamping.** When `σ` is usable but `MAD` is very small (common in quantised integer counters), `MAD` is floored at a fraction of `σ`, and both `z` and `r` are clamped to a sanity bound. The effective divergence is `max(|z|, |r|)`.

### 3.5.3 Adaptive threshold

A fixed 3σ threshold is unsuitable for both very stable and very noisy metrics. The processor scales it by the baseline coefficient of variation:

```text
CV = |σ / μ|
τ = clamp( 3.0 · (1 + 0.25 · min(2.0, CV)), 2.5, 5.0 )
```

The result lies in `[2.5, 5.0]`: stable metrics remain sensitive, noisy metrics require stronger evidence. The trade-off is explicit: a genuine 3σ anomaly on a noisy metric may be missed, which is preferable to flooding the prompt with false alerts.

### 3.5.4 Memory slope and TimeToOOM

For series whose names contain `memory`, `mem`, `rss`, `bytes_used` or `heap`, the processor fits an ordinary least-squares slope `dM/dt` in bytes per second. If a cgroup limit `L` is present and the slope is positive:

```text
remaining = max(0, L − x_peak)
TimeToOOM = remaining / slope
is_oom_risk = (TimeToOOM < 300 s)
```

If no limit is available, a dynamic slope threshold is used:

```text
dynamic = max(10,000, min(50,000, 0.05 · μ))     [bytes/s]
is_oom_risk = slope > dynamic AND (z > 1.5 OR r > 1.5)
```

On RCAEval, metric names such as `checkoutservice_memory` are not accompanied by a cgroup-limit series, so the limit branch does not fire and `TimeToOOM` remains null. The slope branch can still raise an OOM alert. This is a data-coverage limitation of the benchmark, not of the algorithm; a live deployment with cAdvisor supplies the limit series.

### 3.5.5 Severity, sorting and cap

Severity is assigned as follows:

| Condition | Severity |
|---|---|
| OOM risk, or divergence ≥ 2.5τ | CRITICAL |
| Divergence ≥ 1.6τ | HIGH |
| Divergence ≥ τ | MEDIUM |
| Otherwise | Not alerted |

Alerts are sorted by severity and then by decreasing divergence, and truncated to a maximum of ten. The cap is a prompt-budget decision, not a statistical one.

**Table 3.3 — Metric statistics, thresholds and alert rules.**

| Element | Rule |
|---|---|
| Parametric score | `z = (x_peak − μ) / σ` |
| Robust score | `r = 0.6745 · (x_peak − median) / MAD_eff` |
| Dispersion guard | Undefined when `σ = MAD = 0`; relative-change fallback |
| Clamp | All z-like scores bounded |
| Adaptive threshold | `τ = clamp(3.0 · (1 + 0.25·min(2, CV)), 2.5, 5.0)` |
| OOM slope | OLS `dM/dt` over incident memory series |
| TimeToOOM | `(L − x_peak) / slope`, alert below 300 s |
| Alert cap | 10 per case |
| Evidence flag | `has_oom_alert`, `has_latency_anomaly` |

## 3.6 Trace Evidence Extraction and Culprit Localisation

### 3.6.1 Error extraction

A span is treated as erroneous when any of the following holds: `error=true`, `otel.status_code=ERROR`, an HTTP status ≥ 500, or a gRPC code in `{2 UNKNOWN, 4 DEADLINE_EXCEEDED, 14 UNAVAILABLE}`. Error messages and codes are captured from `error.message`, `exception.message`, `error.code`, `exception.type` and `grpc.code`, and span logs are scanned for error events.

### 3.6.2 DAG reconstruction and depth

For each trace, spans are indexed by `spanID`. A parent is taken from the first reference whose type is `CHILD_OF` or `FOLLOWS_FROM`. If the parent is present in the same trace, the child is attached to it and a service-level edge `parent_service → child_service` is added when the services differ. Spans with no resolvable parent become roots. Depth is assigned by DFS from each root:

```text
depth(root) = 0
depth(child) = depth(parent) + 1
```

Whole-trace sampling is what makes this invariant usable. On the reference case, the verifier reports **0 orphaned spans out of 7,759** and **500 of 500 traces with exactly one root**.

```mermaid
flowchart TD
    F["frontendservice · HTTP GET<br/>duration 500 ms · self 20 ms"]
    C["checkoutservice · PlaceOrder<br/>duration 480 ms · self 30 ms"]
    P["paymentservice · Charge<br/>duration 440 ms · self 430 ms"]
    E["emailservice · Send<br/>duration 10 ms · self 10 ms"]

    F --> C
    C --> P
    P --> E

    style P fill:#fee2e2,stroke:#dc2626,stroke-width:2px
```

**Figure 3.4 — Span DAG reconstruction, exclusive self-duration and leaf-culprit selection. The deepest anomalous span (`paymentservice`) is selected over its caller, which is merely waiting.**

### 3.6.3 Self-duration

For every span `s`:

```text
self(s) = max(0, duration(s) − Σ duration(c) for c ∈ children(s))
```

This is the standard exclusive-time calculation. It has two known caveats: concurrent children are double-counted, which can underestimate self-duration and clamp it to zero; and unsampled children attribute their time to the parent, making the parent look slow. Both caveats are documented rather than hidden.

### 3.6.4 Timeout inversion

For an error span with children, the processor checks whether the span is a timeout (`504`, gRPC `4`, or text containing `deadline`, `timeout`, `timed out`, `context deadline exceeded`). If so, a child is added to the bottleneck list when it consumed at least 60 % of the parent's duration **or** its self-duration is at least 50 % of the parent's duration. This encodes the EC-3 hypothesis: the parent reports the timeout, but the child consumed the time.

### 3.6.5 Baseline p99 bottleneck

When baseline traces exist, the processor builds a per-`(service, operation)` distribution of durations. For an incident span with at least three baseline observations:

```text
p99 = 99th percentile of baseline durations
bottleneck = self(s) > max(50 ms, 2 · p99)
```

The absolute 50 ms floor prevents trivial spans from being flagged. This rule is what allows CPU and network-delay faults to be detected even when no span carries an error status.

### 3.6.6 Leaf-culprit selection

Candidate spans are the union of (i) explicit error spans, (ii) timeout-inversion children, and (iii) latency bottlenecks. Candidates are sorted by depth descending; the deepest becomes the trace's culprit and receives three votes. Across traces, the service with the most votes is the trace culprit. The dependency graph is retained for fusion and prompt rendering.

**Table 3.4 — Trace-analysis rules and their purpose.**

| Rule | Formula / condition | Purpose |
|---|---|---|
| Error detection | `error=true`, OTel ERROR, HTTP ≥ 500, gRPC 2/4/14 | Identify failing spans |
| DAG construction | Parent from `CHILD_OF` / `FOLLOWS_FROM` | Preserve call topology |
| Depth | DFS from roots | Measure causal depth |
| Self-duration | `duration − Σ child durations` | Separate own time from waiting |
| Timeout inversion | Child ≥ 60 % of parent, or self ≥ 50 % | Find the child behind a timeout |
| p99 bottleneck | `self > max(50 ms, 2 · p99_baseline)` | Detect latency without error codes |
| Leaf culprit | Deepest candidate, majority vote across traces | Localise the originating service |
| Dependency graph | Distinct-service parent→child edges | Feed fusion and prompt |

### 3.6.7 A known hazard: service-name aliasing

Trace, metric and log sources do not always agree on service names. On the reference case, traces report `frontendservice` while metrics and logs report `frontend`, and metrics also expose a `frontend-external` pseudo-service. Fusion compares service strings exactly. An alias therefore prevents the consensus multiplier from firing, prevents caller–callee propagation from connecting the two names, and prevents the ground-truth badge from matching in the dashboard.

This is a concrete correctness hazard. The planned mitigation is a canonical service-name map applied at ingestion, not case-specific string matching inside the fusion engine.

## 3.7 Multi-Signal Causal Fusion

### 3.7.1 Base signal scoring

Fusion is deterministic and configurable through `config/fusion.yaml`. Each modality contributes a score per service.

**Table 3.5 — Fusion weights, propagation factors and consensus multipliers.**

| Component | Value | Meaning |
|---|---|---|
| `trace_leaf` | 5.0 | Trace culprit evidence |
| `metric_oom` | 6.0 | OOM-risk alert |
| `metric_alert` | 3.0 | Non-OOM metric alert (× severity) |
| `log_novel` | 2.5 | Novel log template (capped at 10) |
| `log_snippet` | 1.0 | Retained log snippet |
| `caller_dampening` | 0.60 | Caller score multiplier when a callee has signal |
| `callee_boost` | 2.0 | Added to an implicated callee |
| `leaf_depth_boost` | 2.0 | Added when culprit depth > 0 |
| 2-modality multiplier | 1.35 | Cross-modal agreement |
| 3-modality multiplier | 1.75 | Full agreement |

Severity multipliers are `CRITICAL 1.5`, `HIGH 1.2`, `MEDIUM 1.0` and `LOW 0.5`.

### 3.7.2 Topological causal propagation

For every caller `A` in the dependency graph with a score, let `F(A)` be its callees that carry any signal:

```text
if F(A) ≠ ∅:
    score(A) ← 0.60 · score(A)
    for B ∈ F(A):
        score(B) ← score(B) + 2.0
```

The rationale is that a caller failing because a downstream callee failed is a symptom, not the cause. The risk is symmetrical: if the true culprit is genuinely the caller (for example, `checkoutservice` under CPU saturation), the rule demotes it and promotes its callees. Chapter 4 shows that this rule helps on average but is not universally correct.

### 3.7.3 Consensus multiplier and ranking

After propagation, a service flagged by exactly two modalities is multiplied by 1.35, and a service flagged by all three by 1.75. Candidates are ranked by final score; ties are broken by insertion order, which is deterministic for a fixed input order.

### 3.7.4 Failure-category likelihood

Each category starts from a prior and accumulates additive evidence. The category with the largest likelihood wins; if the maximum is at most 0.2, the result is `UNKNOWN`.

**Table 3.6 — Failure-category likelihood rules.**

| Condition | Category | Increment |
|---|---|---|
| OOM alert present | EC-1 | +8.0 |
| TimeToOOM < 180 s | EC-1 | +4.0 |
| Latency metric anomaly | EC-2 | +6.5 |
| Bottlenecks present and no error spans | EC-2 | +4.0 |
| Error spans ≥ 2 | EC-3 | +7.0 + min(4.0, depth · 1.5) |
| Exactly one error span | EC-3 | +3.0 |
| Any log snippet | CODE_BUG | +3.5 + min(4.5, novel · 1.5) |
| Infrastructure keyword in snippet | EC-5 | +3.0 per snippet |
| Corruption keyword in snippet | EC-4 | +3.0 per snippet |
| No logs, no metrics, no trace anomaly | EC-4 | +4.0 |

The prior for EC-4 is 0.05 and the others are 0.10. The rules are hand-designed and intentionally transparent; they are the part of the system most in need of empirical or learned calibration.

### 3.7.5 Confidence

For the modalities that voted for the top service, let `c_m` be the modality certainty:

```text
c_metrics = clamp(max_divergence / 8.0, 0.40, 0.95)
c_traces  = clamp(0.45 + 0.15 · depth, 0.50, 0.95)
c_logs    = clamp(0.35 + 0.10 · min(5, snippets), 0.35, 0.90)
```

Evidence support is the noisy-OR combination

```text
support = 1 − Π (1 − c_m)
```

and the score margin is

```text
margin = clamp((S_top − S_runner-up) / S_top, 0.10, 1.0)
confidence = clamp(support · (0.65 + 0.35 · margin), 0.50, 0.95)
```

The floor prevents the system from ever reporting low confidence; the cap prevents it from reporting certainty. Both are deliberate product choices, and both are limitations from a probabilistic standpoint. The confidence is a ranking heuristic, not a calibrated probability. Chapter 4 quantifies this.

The aggregate CSVs shipped with the repository were produced before this margin-based clamp was introduced: they contain confidence values between 0.75 and 0.98, with a mean of 0.959. The current code enforces `[0.50, 0.95]`. The discrepancy is a provenance issue, not a difference in the Top@k computation, and it is listed explicitly in Section 4.9.

### 3.7.6 Worked arithmetic

For `re2ob_checkoutservice_cpu_1`, the stored artifact from the recorded evaluation shows the following.

| Service | Metric contribution | Trace contribution | Topology | Consensus | Final |
|---|---:|---:|---:|---:|---:|
| currencyservice | 4.5 | 7.0 | +2.0 | ×1.35 | **18.225** |
| emailservice | 9.0 | 0 | +2.0 | ×1.0 | 11.0 |
| redis | 9.0 | 0 | — | ×1.0 | 9.0 |
| checkoutservice | 13.5 | 0 | ×0.60 | ×1.0 | 8.1 |
| frontend | 4.5 | 0 | — | ×1.0 | 4.5 |
| cartservice | 4.5 | 0 | — | ×1.0 | 4.5 |

The stored artifact's arithmetic is exactly reproducible from its stored inputs: `checkoutservice` is dampened to 8.1, `currencyservice` receives the callee boost and two-modality multiplier, and the ranking is `currencyservice > emailservice > redis > checkoutservice`. The example also shows the limitation of topological dampening: the ground-truth service is `checkoutservice`, and the rule demotes it because its callees have signals.

The stored artifact predates the current fusion/confidence revision. Re-running the same case with the current working tree yields a different score vector (`currencyservice 13.0`, `recommendationservice 11.0`, `checkoutservice 6.6`) and a confidence of 0.67. The rules illustrated above are unchanged in kind, but the weights and propagation inputs are not identical. Section 4.7.1 records this spot check and Section 4.9 explains its consequence for the aggregate numbers.

## 3.8 Token-Budgeted, Anonymised Prompt Assembly

```mermaid
flowchart LR
    F["Fusion output<br/>ranked services · votes<br/>category · confidence"] --> P["Prompt assembler<br/>anonymise run_id<br/>order: traces → metrics → logs"]
    P --> B{"BPE budget<br/>≤ 2,400 + 300 system"}
    B --> G["Gemini 2.5 Flash<br/>schema-constrained JSON"]
    B --> R["Local Telemetry-RAG<br/>deterministic report"]
    G --> O["RCAReport + artifact"]
    R --> O
```

**Figure 3.5 — Fusion, prompt assembly and diagnosis pipeline.**

### 3.8.1 Budget equation

The prompt assembler uses `tiktoken` with the `cl100k_base` encoding and a local cache for offline use. The configured total is 2,400 tokens, with a 300-token reserve for the system instruction:

```text
B_total    = 2,400
B_system   = 300
B_effective = max(400, 2,400 − 300) = 2,100
B_fixed    = 120
B_elastic  = max(300, 2,100 − 120) = 1,980
```

Allocation is elastic: traces may use up to 45 % of the elastic pool, metrics up to 35 %, and logs absorb the remainder.

**Table 3.7 — Prompt-budget allocation.**

| Section | Cap | Floor | Rollover |
|---|---:|---:|---|
| Traces | `min(needed, 0.45 · 1,980) = 891` | 250 | Unused rolls to logs |
| Metrics | `min(needed, 0.35 · 1,980) = 693` | 200 | Unused rolls to logs |
| Logs | Remaining elastic pool | 200 | Absorbs unused budget |
| Total evidence | ≤ 1,980 | — | Plus 120 fixed + 300 system < 2,500 |

In `logs-only` mode, the log section receives the entire elastic pool. In `logs-metrics` and `logs-traces`, the absent section's allocation rolls into logs.

### 3.8.2 Section order and truncation

The prompt is rendered in a fixed order:

```text
### Incident Reference ID: INC-XXXXXXXX
### Service Dependency Graph (Caller -> Callees)
### Distributed Trace Analysis
### Metric Anomaly Alerts
### Extracted Log Evidence
Analyze the telemetry evidence above ...
```

Traces are placed first because they carry the most structural information; logs are last because they are the most elastic. If a section exceeds its allocation, `truncate_to_tokens` counts the suffix, reserves its tokens, and slices the encoded text so that the rendered section still ends with a visible truncation marker.

### 3.8.3 Anonymisation

The raw `run_id` is replaced by

```text
opaque_id = "INC-" + SHA-256(run_id)[0:8].upper()
```

This matters because RCAEval identifiers encode the answer: `re2ob_checkoutservice_cpu_1` literally names the faulty service and the fault type. An LLM that sees the identifier could “diagnose” without reading the evidence. The current code anonymises correctly. Any cached artifact produced before this change must be regenerated before it is used in a claim; this is part of the reproduction protocol in Appendix B.

### 3.8.4 Verified token accounting

On the reference case, the current code renders a prompt of **1,334 tokens**: 889 trace tokens, 405 metric tokens, 0 log tokens, and 40 tokens of headers and instructions. A stored artifact from an earlier revision recorded 1,321 tokens for the same case. In both cases, re-counting the rendered string with `tiktoken` returns the reported total exactly, so the accounting matches and the prompt is comfortably below both the 2,400-token configured total and the 2,500-token project ceiling.

## 3.9 LLM Diagnosis and Deterministic Local Fallback

### 3.9.1 Gemini structured output

When `GEMINI_API_KEY` is configured, `GeminiRCAClient` calls **Gemini 2.5 Flash** (configurable through `GEMINI_MODEL`) with `temperature = 0.1`, a 30-second timeout, and a response schema derived from the `RCAReport` Pydantic model. The schema requires a root-cause service, a ranked culprit list, a failure category, a confidence in `[0,1]`, a summary, evidence triangulation and remediation steps. If validation fails, the client retries once with the validation error appended. Transient rate-limit, quota, 503, timeout, unavailable and overloaded errors are retried up to three times with exponential backoff.

### 3.9.2 Local Telemetry-RAG fallback

When no key is configured, when `--no-llm` is passed, or when a live call fails in non-strict mode, the system constructs a deterministic `RCAReport` directly from the fusion output: the first ranked candidate becomes `root_cause_service`, the top three become `culprit_services`, the hypothesised category becomes `failure_category`, the fusion confidence becomes `confidence_score`, and the evidence triangulation is filled from the localised evidence. The artifact records `engine_type = TELEMETRY_RAG_LOCAL`.

This fallback is what makes the reported evaluation reproducible. It also means that the reported accuracy measures the **localisers and fusion**, not the LLM. Any statement about LLM reasoning would require a separate, explicitly labelled live-Gemini experiment.

## 3.10 Evaluation Methodology

### 3.10.1 Metrics

For each case, let `C = [c_1, c_2, …]` be the ranked candidate services and `g` the ground-truth service:

```text
Top@1 = 1  iff c_1 = g
Top@3 = 1  iff g ∈ {c_1, c_2, c_3}
MRR   = 1 / rank(g)   if g ∈ C, else 0
```

Aggregation is the arithmetic mean over cases, overall and per fault type.

### 3.10.2 Fault-category mapping

RCAEval fault labels are mapped to ObservaSage categories as follows:

| RCAEval label | Category |
|---|---|
| `MEM`, `MEMORY`, `OOM`, `F5` | EC-1 OOM |
| `DELAY`, `NET_DELAY`, `LOSS`, `NET_LOSS`, `CPU`, `F2`, `F3`, `F4` | EC-2 Latency |
| `CRASH`, `F1` | EC-3 Cascade |
| `CORRUPT` | EC-4 Silent |
| `DISK`, `SOCKET`, `SOCKET-CONNECTION`, `PARTITION` | EC-5 Infra |

An unmapped label is scored as a category miss. Some mappings are debatable: packet loss is mapped to latency rather than infrastructure, and disk I/O is mapped to infrastructure rather than resource exhaustion. The mapping shapes the category-accuracy metric and is therefore reported explicitly.

### 3.10.3 Error buckets

Every outcome is classified into one of the following buckets: `hit`, `category_miss`, `ranking_miss`, `localization_miss` or `localization_and_category_miss`. The buckets separate “wrong service” from “right service, wrong fault class”, which is essential for interpreting the results.

### 3.10.4 Ablation configurations

| Mode | Logs | Metrics | Traces | Purpose |
|---|:---:|:---:|:---:|---|
| `logs-only` | ✓ | — | — | LogSage baseline |
| `logs-metrics` | ✓ | ✓ | — | Resource-aware baseline |
| `logs-traces` | ✓ | — | ✓ | Path-aware baseline |
| `fusion` | ✓ | ✓ | ✓ | Full ObservaSage |

## 3.11 Persistence, API and Dashboard

Every `(case, mode)` pair can be persisted as a JSON artifact under `results/artifacts/<case_id>/<mode>.json`. The artifact contains the case metadata, stage timings, localised evidence, fusion scores and votes, category likelihoods, prompt preview and token breakdown, the `RCAReport`, and the evaluation record. This is the unit of auditability: a reviewer can recompute the score from the stored evidence without re-running the pipeline.

Results are also written to per-mode CSV files and to a consolidated paper table. An optional PostgreSQL store keeps the same records in a JSONB column with a GIN index, and a FastAPI backend exposes `GET /api/health`, `GET /api/cases`, `GET /api/case/{id}`, `GET /api/case/{id}/analysis`, `GET /api/case/{id}/compare`, `GET /api/case/{id}/score`, `POST /api/analyze`, `GET /api/evaluate`, `GET /api/compare` and a `WS /ws/diagnose` stage stream. The single-page dashboard provides case filtering, four-mode comparison, an interactive call-graph DAG, metric and log inspection, prompt inspection and live re-runs.

Langfuse instrumentation is optional. When configured, it wraps the log, metric, trace, fusion/prompt and diagnosis stages and records evaluation scores. When it is not configured, or when `--no-langfuse` is passed, the instrumentation is a no-op with negligible overhead.

## 3.12 Determinism, Complexity and Reproducibility

**Determinism.** Given the same snapshot and configuration, the localisers and fusion are deterministic. Trace iteration follows input order; ties in the dependency-boost pass follow insertion order; and the local report is a pure function of the fusion output. The only non-deterministic component is a live LLM call, which is why the reported evaluation uses the local mode.

**Complexity.** Let `L` be the number of log lines, `M` the number of metric series with average length `T`, and `S` the number of spans. Log mining and filtering are approximately `O(L)` with template-cluster lookup; metric processing is `O(M·T)` for statistics and slope; trace processing is `O(S)` for DAG construction and DFS, plus the baseline percentile computation. Fusion is `O(V + E)` over services and dependency edges. Prompt assembly is `O(P)` in rendered characters plus a BPE encode of the result.

**Reproducibility.** The repository pins Python ≥ 3.11, uses Pydantic v2 schemas, caches the `tiktoken` encoding locally, and records the engine type in every artifact. The test suite contains 56 tests covering schemas, ingestion, each processor, fusion and prompt accounting, the LLM client, the evaluation harness, the API and the PostgreSQL store. All 56 pass in the review environment.

---

# CHAPTER 4 — IMPLEMENTATION AND RESULTS

## 4.1 Implementation Environment and Module Map

| Layer | Technology / module |
|---|---|
| Language and packaging | Python 3.11+, `pyproject.toml`, `hatchling` |
| Data validation | Pydantic v2 (`src/schemas/`) |
| Log parsing | Drain3 (`src/log_processor/miner.py`, `config/drain3.ini`) |
| Metrics | NumPy/SciPy statistics (`src/metrics_processor/processor.py`) |
| Traces | Span DAG and DFS (`src/trace_processor/processor.py`) |
| Fusion | Deterministic scoring (`src/fusion/engine.py`, `config/fusion.yaml`) |
| RAG orchestration | `src/rag/retriever.py` |
| Prompting | tiktoken `cl100k_base` (`src/llm/prompt.py`) |
| LLM | `google-genai`, Gemini 2.5 Flash (`src/llm/client.py`) |
| Observability | Optional Langfuse tracing (`src/llm/langfuse_tracer.py`) |
| Evaluation | Top@k, MRR, taxonomy, buckets (`src/eval/`) |
| Persistence | JSON artifacts, CSV, PostgreSQL JSONB (`src/db/`) |
| Interface | FastAPI, WebSocket, static dashboard (`src/api/`) |
| Live stack | Docker Compose, cAdvisor, Prometheus, Jaeger, OTel collector, flagd |

## 4.2 Benchmark Dataset and Fault Taxonomy

RCAEval contains **735 registered failure cases** across nine suites: RE1-OB, RE1-SS, RE1-TT, RE2-OB, RE2-SS, RE2-TT, RE3-OB, RE3-SS and RE3-TT. Of these, **239 cases have complete tri-modal telemetry** (logs, metrics and traces) and are usable by the full pipeline. The present evaluation uses the **RE2-OB (Online Boutique)** suite: **90 cases, 15 per fault type**, covering CPU stress, memory pressure, network delay, packet loss, disk I/O and socket faults.

**Table 4.1 — Composition of the RCAEval benchmark and the evaluated subset.**

| Item | Value |
|---|---|
| Registered cases in `cases.parquet` | 735 |
| Complete tri-modal cases | 239 |
| Evaluated suite | RE2-OB |
| Evaluated cases | 90 |
| Fault types | 6 (CPU, DELAY, DISK, LOSS, MEM, SOCKET) |
| Cases per fault type | 15 |
| Baseline window | 600 s before injection |
| Incident window | 300 s after injection |
| Trace sampling | Whole traces, parent–child chains preserved |

## 4.3 Experimental Protocol

Each case is converted to a `TelemetrySnapshot` once and analysed in four modes. All modes use the same snapshot, the same localisers and the same evaluation code; only the set of signals admitted to fusion changes. The reported run uses deterministic local diagnosis (`--no-llm --no-langfuse`) so that the numbers measure the pipeline rather than an external API. Each case produces an artifact, and the per-mode CSVs are aggregated into the paper table.

## 4.4 Overall Ablation Results

**Table 4.2 — Overall four-way ablation results on RE2-OB (90 cases).**

| Mode | Signals | Cases | Top@1 | Top@3 | MRR | Category accuracy |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `logs-only` | Logs | 90 | 10.00 % | 10.00 % | 0.1000 | 0.00 % |
| `logs-metrics` | Logs + metrics | 90 | 60.00 % | 93.33 % | 0.7481 | 54.44 % |
| `logs-traces` | Logs + traces | 90 | 24.44 % | 30.00 % | 0.2722 | 26.67 % |
| **`fusion`** | **Logs + metrics + traces** | **90** | **71.11 %** | **96.67 %** | **0.8296** | **42.22 %** |

```mermaid
xychart-beta
    title "Top@1 and Top@3 by configuration (RE2-OB, n = 90)"
    x-axis ["logs-only", "logs-metrics", "logs-traces", "fusion"]
    y-axis "Accuracy (%)" 0 --> 100
    bar [10.00, 60.00, 24.44, 71.11]
    line [10.00, 93.33, 30.00, 96.67]
```

**Figure 4.1 — Four-way ablation on 90 RE2-OB cases. Bars: Top@1; line: Top@3.**

The ranking is clear: fusion gives the best Top@1, Top@3 and MRR. Metrics provide the largest single addition, traces provide less on their own, and the combination is better than either two-signal configuration. The gain from `logs-metrics` (60.00 %) to `fusion` (71.11 %) is 11.11 percentage points in Top@1 and 3.34 points in Top@3, which is consistent with the hypothesis that traces resolve a subset of cases in which resource metrics alone point at the wrong service.

## 4.5 Per-Fault Analysis and Interpretation

**Table 4.3 — Per-fault results in full-fusion mode (15 cases per fault).**

| Fault type | Top@1 | Top@3 | MRR | Category accuracy |
|---|---:|---:|---:|---:|
| CPU | 80.00 % | 86.67 % | 0.833 | 100.00 % |
| DELAY | 73.33 % | 100.00 % | 0.856 | 100.00 % |
| DISK | 80.00 % | 100.00 % | 0.889 | 0.00 % |
| LOSS | 46.67 % | 100.00 % | 0.711 | 46.67 % |
| MEM | 60.00 % | 93.33 % | 0.756 | 6.67 % |
| SOCKET | 86.67 % | 100.00 % | 0.933 | 0.00 % |
| **Overall** | **71.11 %** | **96.67 %** | **0.830** | **42.22 %** |

```mermaid
xychart-beta
    title "Fusion Top@1 by fault type (n = 15 each)"
    x-axis ["CPU", "DELAY", "DISK", "LOSS", "MEM", "SOCKET"]
    y-axis "Top@1 (%)" 0 --> 100
    bar [80.00, 73.33, 80.00, 46.67, 60.00, 86.67]
```

**Figure 4.2 — Per-fault Top@1 accuracy in fusion mode.**

**Logs-only (10.00 %).** Logs are nearly useless for this fault mix. CPU and socket faults are not localised at all from logs, and delay and memory faults are localised in fewer than 7 % of cases. This is not a defect of the implementation; it is the phenomenon the project set out to address. The one exception is disk faults (20.00 %), where error lines sometimes name the affected component.

**Logs + metrics (60.00 %).** Metrics are the strongest single addition. CPU (73.33 %), disk (86.67 %) and memory (60.00 %) improve sharply because resource stress is directly observable in the counters. Delay (40.00 %) and loss (33.33 %) remain weaker because the injected faults do not always produce a distinctive resource signature, and because near-zero-variance counters can still dominate the alert list even after clamping.

**Logs + traces (24.44 %).** Traces alone are weaker than metrics. The leaf-culprit heuristic tends to select the service where time is spent, which is often the entry point when latency propagates upward. CPU localisation is only 6.67 %, and memory 20.00 %. Traces do help on delay (33.33 %) and loss (33.33 %), where the call path carries more information than the counters.

**Fusion (71.11 %).** Fusion combines the complementary strengths: CPU rises to 80.00 %, socket to 86.67 %, disk to 80.00 %, delay to 73.33 % and memory to 60.00 %. The weak point is loss (46.67 % Top@1), although its Top@3 is 100 %, which means the correct service is almost always in the candidate set but is often ranked below a false positive.

**Top@3 as a retrieval metric.** The gap between Top@1 (71.11 %) and Top@3 (96.67 %) indicates that the localisers usually retrieve the true service but the ranking rule does not always place it first. This is a useful diagnostic: it suggests that improvements should target scoring and ranking rather than evidence extraction. In a human-in-the-loop deployment, a 96.67 % Top@3 candidate set is already a useful triage aid.

**Category accuracy (42.22 %).** Category inference is the weakest part of the system. CPU and delay are classified perfectly, but disk and socket are never mapped to the infrastructure category, and memory is mapped to EC-1 in only 6.67 % of cases. In the local mode, the rules that add EC-1 likelihood require a strong memory signal, while the latency rules fire on any bottleneck. The result is a collapse toward EC-2: 78 of 90 predictions are EC-2. This is reported as an open problem, not as a success.

## 4.6 Error-Bucket Analysis

**Table 4.4 — Error-bucket distribution per configuration.**

| Mode | Hit | Category miss | Ranking miss | Localisation miss | Localisation + category miss |
|---|---:|---:|---:|---:|---:|
| `logs-only` | 0 | 9 | 0 | 0 | 81 |
| `logs-metrics` | 33 | 21 | 14 | 2 | 20 |
| `logs-traces` | 6 | 16 | 0 | 18 | 50 |
| `fusion` | 27 | 37 | 9 | 2 | 15 |

The bucket distribution explains the headline numbers. Fusion has the fewest total localisation failures (`ranking_miss` 9 + `localisation_miss` 2 + `localisation_and_category_miss` 15 = 26), but 37 outcomes are `category_miss`: the service is correct and the fault class is wrong. This is why the service-localisation metrics look strong while category accuracy looks weak. A system optimised only for Top@1 would appear better than it is; a system optimised only for category accuracy would hide the localisation gain. Both are therefore reported.

## 4.7 Verification and Validation

**Table 4.5 — Verification checks and observed outcomes.**

| Check | Method | Observed outcome |
|---|---|---|
| Unit and integration tests | `pytest tests/ -q` | 56 passed |
| Baseline strictly before injection | Adapter audit | Pass |
| Trace DAG integrity | Orphan count and root count on the reference case | 0 / 7,759 orphan spans; 500 / 500 single-root traces |
| Incident traces present | Reference case | 500 traces / 7,759 spans |
| Prompt anonymisation | Search prompt for case ID | Opaque `INC-97BF1C72`; case ID absent in current code |
| Token accounting | Recount rendered prompt with `tiktoken` | Current: 1,334 = 1,334; stored artifact: 1,321 = 1,321; both below 2,400 |
| Z-score reproducibility | Recompute from stored baseline statistics | Reproducible |
| Confidence range | Code audit and stored CSV audit | Current code enforces `[0.50, 0.95]`; stored CSVs contain 0.75–0.98 |
| Determinism | Re-run same case in local mode | Identical ranking and score for a fixed snapshot |

Two validation results deserve emphasis. First, the DAG integrity check shows that whole-trace sampling works: no parent reference is broken, and every sampled trace has a single root. Second, the token check shows that the BPE accounting is exact rather than estimated. Both properties are necessary for the evaluation to mean what it claims.

### 4.7.1 Artifact provenance spot check

A report that claims reproducibility must distinguish between “the recorded aggregate result” and “the result the current code produces.” The distinction is material here.

The recorded 90-case CSVs contain confidence values from 0.75 to 0.98 (mean 0.959) and report `TELEMETRY_RAG_LOCAL` for every case. Re-running the reference case `re2ob_checkoutservice_cpu_1` in fusion mode with the current working tree produces:

| Quantity | Stored artifact | Current code |
|---|---|---|
| First-ranked service | `currencyservice` (18.225) | `currencyservice` (13.0) |
| Second-ranked service | `emailservice` (11.0) | `recommendationservice` (11.0) |
| Ground-truth `checkoutservice` rank | 4 | 3 |
| Top@1 / Top@3 | 0 / 1 | 0 / 1 |
| Confidence | 0.98 | 0.67 |
| Prompt tokens | 1,157 (old sampling) | 1,334 |
| Category prediction | EC-2 | EC-2 |

The Top@1/Top@3 outcomes agree on this case, but the score vector, confidence and prompt length do not. The correct conclusion is not that the recorded 90-case table is wrong; it is that **the table must be regenerated under the current commit before its confidence distribution and exact scores are quoted as reproducible**. The aggregate Top@k values remain the project's recorded benchmark result, and Section 4.8 phrases the claim accordingly.

The verifier is not a substitute for a full re-run. Cached artifacts must be regenerated when the prompt or sampling code changes, and artifacts should carry the code revision that produced them. The reproduction protocol in Appendix B makes this explicit.

## 4.8 Discussion: What the Results License

The results license the following claims:

1. In the **recorded** 90-case RE2-OB evaluation, with the deterministic local engine, full fusion ranked the ground-truth service first in **71.11 %** of cases, in the top three in **96.67 %**, and achieved an MRR of **0.8296**. These are the aggregate results in `results/paper_table.md`; Appendix B specifies the regeneration required before they are treated as reproducible under the current commit.
2. Fusion outperformed logs-only, logs + metrics and logs + traces on Top@1, Top@3 and MRR in this evaluation.
3. The improvement is largest where the additional signals carry information that logs do not: CPU, memory, disk and socket faults.
4. The evidence pipeline is inspectable: every score can be recomputed from stored evidence, and the prompt is under the stated token ceiling.

The results do **not** license the following claims:

1. **A claim about Gemini or any LLM.** All persisted results are `TELEMETRY_RAG_LOCAL`. Live LLM diagnosis is implemented but was not the evaluated engine.
2. **A claim about all 239 complete cases or all nine suites.** Only RE2-OB (90 cases) was evaluated.
3. **A claim that confidence is calibrated.** The confidence is a bounded heuristic and is known to be over-confident on a subset of predictions.
4. **A claim that failure-category inference is reliable.** It is 42.22 % overall and near zero for several fault types.
5. **A claim of real-time performance.** Stage timings are recorded per artifact, but no comparative latency benchmark is reported here.

## 4.9 Limitations and Threats to Validity

**Table 4.6 — Limitations, evidence and planned mitigation.**

| ID | Limitation | Evidence | Mitigation |
|---|---|---|---|
| L1 | Category collapse toward EC-2 | 78 / 90 predictions are EC-2; MEM → EC-1 in 1 / 15 | Re-weight evidence rules; use metric slope for EC-1; calibrate on a holdout |
| L2 | Confidence is not calibrated | Stored confidences 0.75–0.98, mean 0.959; current clamp is `[0.50, 0.95]`; high-confidence errors exist | Report Brier score and reliability curves; fit calibration on held-out cases |
| L3 | Reported engine is local, not LLM | 90 / 90 fusion CSVs and 362 / 362 persisted artifacts are `TELEMETRY_RAG_LOCAL` | Run a labelled live-Gemini experiment and report it separately |
| L4 | Service-name aliasing | `frontendservice` vs `frontend`; `frontend-external` pseudo-service | Canonical service-name map at ingestion |
| L5 | Single-suite evaluation | 90 / 239 complete cases, RE2-OB only | Evaluate RE2-TT, RE3-OB and RE3-TT |
| L6 | TimeToOOM limit branch untested on RCAEval | No cgroup-limit series in benchmark metrics | Add a limit series or report the slope branch separately |
| L7 | Artifact provenance | Cached artifacts predate code changes; reference-case scores and confidence differ from current code | Regenerate all modes; stamp `code_commit`, config hash and prompt hash |
| L8 | Prompt budget terminology | 2,400 configured total vs 2,500 project ceiling | State both explicitly; keep the 300-token system reserve |
| L9 | Replay vs live gap | Accuracy uses Path A | Report Path B as a demonstration, not as an accuracy claim |
| L10 | Service-level labels | Ground truth names a service, not a span | Add span-level evaluation where labels permit |

**Construct validity.** Top@1 measures whether the first ranked service matches a service-level label. It does not measure whether the explanation or remediation is correct. Category accuracy measures agreement with a mapping that is itself debatable for disk and loss faults.

**Internal validity.** The replay baseline is the same case's pre-injection window. This controls for workload and version but is in-sample calibration. Metric alerts are capped at ten for prompt reasons, so a true anomaly outside the top ten is invisible to fusion.

**External validity.** The results come from one benchmark suite with injected faults on a small service topology. They should not be generalised to production traffic, to larger topologies, or to fault types not represented in the benchmark.

## 4.10 Relation to Prior Work

Direct numerical comparison with MicroRCA, MRCA or LogSage is not meaningful because the datasets, fault mixes, label granularity and evaluation protocols differ. MicroRCA reports precision and mean average precision on its own benchmark [2]; MRCA reports metric-level localisation on two benchmarks [11]; LogSage reports CI/CD diagnosis and remediation in an industrial setting [3]. ObservaSage reports service-level Top@k and MRR on RCAEval. The appropriate comparison is therefore qualitative, as in Table 2.2, plus a like-for-like comparison against its own single-signal ablations.

The ablation is the strongest evidence the project can offer at this stage: on the same 90 cases, with the same ingestion and evaluation code, adding metrics and traces to logs raises Top@1 from 10.00 % to 71.11 % and Top@3 from 10.00 % to 96.67 %. That is an internally valid statement about this implementation and this benchmark, and it is exactly the statement the research question requires.

---

# CHAPTER 5 — CONCLUSION AND FUTURE WORK

## 5.1 Conclusion

ObservaSage extends LogSage's log-only diagnosis into a three-signal root cause analysis framework. The system ingests telemetry through a deterministic benchmark path and a live OpenTelemetry path, normalises both into a typed snapshot, and applies three independent localisers: a LogSage-faithful log funnel, a statistical metric detector with OOM projection, and a trace analyser that combines DAG topology, self-duration, timeout inversion and leaf-culprit localisation. A deterministic fusion engine converts the localised evidence into ranked service candidates, a failure category and a confidence value, and a token-bounded, anonymised prompt supports either Gemini structured diagnosis or a deterministic local report.

The recorded evaluation on 90 tri-modal RE2-OB cases shows that the multi-signal approach is substantially better than any single signal for service localisation: Top@1 rises from 10.00 % with logs alone to 71.11 % with full fusion, and Top@3 reaches 96.67 %. The result also shows where the remaining work lies. Fault-category inference is only 42.22 %, the confidence is a heuristic rather than a calibrated probability, and the reported numbers come from the local deterministic engine rather than from live LLM reasoning. These limitations are stated explicitly because the value of the framework depends on the credibility of its claims.

The project's practical contribution is a reproducible, auditable pipeline: every diagnosis can be traced back to a snippet, an alert, a span or a score, and every prompt can be recounted to the token. That property is more valuable for an academic prototype than an unverified headline accuracy.

## 5.2 Future Work

1. **Live LLM evaluation.** Run the same 90 cases with Gemini enabled, label the engine type, and report localisation and explanation quality separately. Compare structured-output and free-text prompting.
2. **Confidence calibration.** Replace the floor-and-cap heuristic with a calibrated model trained on held-out cases; report Brier score, expected calibration error and reliability curves.
3. **Category inference.** Replace the additive likelihood rules with evidence-conditioned weights, add explicit EC-1 detection from memory slope, and evaluate per-fault confusion matrices.
4. **Cross-suite generalisation.** Evaluate RE2-TT (Train Ticket), RE3-OB and RE3-TT, and report transfer results. The benchmark already contains 239 complete tri-modal cases.
5. **Service-name normalisation.** Introduce a canonical service registry at ingestion so that trace, metric and log names align before fusion.
6. **Span-level evaluation.** Where labels permit, evaluate culprit-span localisation in addition to service localisation.
7. **Ranking improvements.** Since Top@3 is 96.67 %, focus on re-ranking: learned fusion weights, pairwise ranking loss, or a small calibrated classifier over evidence features.
8. **Streaming deployment.** Adapt the batch pipeline to a streaming incident detector with sliding windows and incremental Drain3 state.
9. **Safe remediation.** Add tool-calling remediation behind human approval, with dry-run validation and rollback, following the caution recommended in the LLM-remediation literature [27]–[31].
10. **Artifact provenance.** Stamp every artifact with the code revision, configuration hash and prompt hash so that cached results cannot silently outlive the code that produced them.

---

# REFERENCES

[1] M. Usman, S. Ferlin, A. Brunstrom, and J. Taheri, “A Survey on Observability of Distributed Edge & Container-Based Microservices,” *IEEE Access*, vol. 10, pp. 86904–86919, 2022, doi: 10.1109/ACCESS.2022.3193102.

[2] W. Li, J. Tordsson, E. Elmroth, and O. Kao, “MicroRCA: Root Cause Localization of Performance Issues in Microservices,” in *Proc. IEEE/IFIP NOMS*, 2020, doi: 10.1109/NOMS47738.2020.9110353.

[3] W. Xu et al., “LogSage: An LLM-Based Framework for CI/CD Failure Detection and Remediation with Industrial Validation,” in *Proc. 40th IEEE/ACM Int. Conf. Automated Software Engineering (ASE)*, 2025, pp. 3742–3753, doi: 10.1109/ASE63991.2025.00310.

[4] S. Kumar, “ObservaSage: Multi-Signal AI Root Cause Analysis,” GitHub repository, 2026. [Online]. Available: https://github.com/sivakumar232/observesage

[5] L. M. Barata, S. Sequeira, E. Lopes, P. R. M. Inácio, and M. M. Freire, “Anomaly detection and root-cause identification in microservices: a survey,” *Cluster Computing*, vol. 29, art. 309, 2026, doi: 10.1007/s10586-026-06095-9.

[6] S. Zhang et al., “Failure Diagnosis in Microservice Systems: A Comprehensive Survey and Analysis,” *ACM Trans. Softw. Eng. Methodol.*, vol. 35, no. 1, art. 2, 2026, doi: 10.1145/3715005.

[7] D. Roy et al., “Exploring LLM-based agents for root cause analysis,” in *Companion Proc. 32nd ACM Int. Conf. Foundations of Software Engineering*, 2024, pp. 208–219, doi: 10.1145/3663529.3663841.

[8] Z. Wang et al., “RCAgent: Cloud root cause analysis by autonomous agents with tool-augmented large language models,” in *Proc. 33rd ACM Int. Conf. Information and Knowledge Management*, 2024, pp. 4966–4974, doi: 10.1145/3627673.3680016.

[9] X. Zhang et al., “Automated root causing of cloud incidents using in-context learning with GPT-4,” in *Companion Proc. 32nd ACM Int. Conf. Foundations of Software Engineering*, 2024, pp. 266–277, doi: 10.1145/3663529.3663846.

[10] D. Goel et al., “X-lifecycle learning for cloud incident management using LLMs,” arXiv:2404.03662, 2024.

[11] Y. Wang, Z. Zhu, Q. Fu, Y. Ma, and P. He, “MRCA: Metric-level Root Cause Analysis for Microservices via Multi-Modal Data,” in *Proc. 39th IEEE/ACM Int. Conf. Automated Software Engineering*, 2024, pp. 1057–1068, doi: 10.1145/3691620.3695485.

[12] L. Pham, H. Zhang, H. Ha, F. Salim, and X. Zhang, “RCAEval: A Benchmark for Root Cause Analysis of Microservice Systems with Telemetry Data,” in *Companion Proc. ACM Web Conference*, 2025, doi: 10.1145/3701716.3715290.

[13] P. He, J. Zhu, Z. Zheng, and M. R. Lyu, “Drain: An online log parsing approach with fixed depth tree,” in *Proc. IEEE Int. Conf. Web Services*, 2017, pp. 33–40, doi: 10.1109/ICWS.2017.13.

[14] M. Du, F. Li, G. Zheng, and V. Srikumar, “DeepLog: Anomaly detection and diagnosis from system logs through deep learning,” in *Proc. ACM SIGSAC Conf. Computer and Communications Security*, 2017, pp. 1285–1298, doi: 10.1145/3133956.3134015.

[15] W. Meng et al., “LogAnomaly: Unsupervised detection of sequential and quantitative anomalies in unstructured logs,” in *Proc. IJCAI*, 2019, pp. 4739–4745, doi: 10.24963/ijcai.2019/658.

[16] X. Zhang et al., “Robust log-based anomaly detection on unstable log data,” in *Proc. ESEC/FSE*, 2019, pp. 807–817, doi: 10.1145/3338906.3338931.

[17] F. Hassan, N. Meng, and X. Wang, “UniLoc: Unified fault localization of continuous integration failures,” *ACM Trans. Softw. Eng. Methodol.*, vol. 32, no. 6, art. 136, 2023, doi: 10.1145/3593799.

[18] A. K. Arani, T. H. M. Le, M. Zahedi, and M. A. Babar, “Systematic literature review on application of learning-based approaches in continuous integration,” *IEEE Access*, vol. 12, pp. 135419–135450, 2024, doi: 10.1109/ACCESS.2024.3424276.

[19] V.-H. Le and H. Zhang, “Log-based anomaly detection with deep learning: how far are we?,” in *Proc. ICSE*, 2022, pp. 1356–1367, doi: 10.1145/3510003.3510155.

[20] V.-H. Le and H. Zhang, “Log-based anomaly detection without log parsing,” in *Proc. ASE*, 2022, pp. 492–504, doi: 10.1109/ASE51524.2021.9678773.

[21] Y. Xiao, V.-H. Le, and H. Zhang, “Demonstration-free: Towards more practical log parsing with large language models,” in *Proc. ASE*, 2024, pp. 153–165, doi: 10.1145/3691620.3694994.

[22] Y. Liu et al., “LogPrompt: Prompt engineering towards zero-shot and interpretable log analysis,” in *Proc. ICSE Companion*, 2024, pp. 364–365, doi: 10.1145/3639478.3643108.

[23] J. Qi et al., “LogGPT: Exploring ChatGPT for log-based anomaly detection,” in *Proc. IEEE Int. Conf. High Performance Computing & Communications*, 2023, pp. 273–280, doi: 10.1109/HPCC-DSS-SmartCity-DependSys60770.2023.00045.

[24] S. Shan et al., “Face it yourselves: An LLM-based two-stage strategy to localize configuration errors via logs,” in *Proc. ACM SIGSOFT ISSTA*, 2024, pp. 13–25, doi: 10.1145/3650212.3652106.

[25] C. Almodovar, F. Sabrina, S. Karimi, and S. Azad, “LogFit: Log anomaly detection using fine-tuned language models,” *IEEE Trans. Netw. Service Manag.*, vol. 21, no. 2, pp. 1715–1723, 2024, doi: 10.1109/TNSM.2024.3358730.

[26] H. Ju, “Reliable online log parsing using large language models with retrieval-augmented generation,” in *Proc. IEEE ISSRE Workshops*, 2024, pp. 99–102, doi: 10.1109/ISSREW63542.2024.00055.

[27] K. Sarda et al., “Leveraging large language models for the auto-remediation of microservice applications: An experimental study,” in *Companion Proc. ACM FSE*, 2024, pp. 358–369, doi: 10.1145/3663529.3663855.

[28] T. Ahmed et al., “Recommending root-cause and mitigation steps for cloud incidents using large language models,” in *Proc. ICSE*, 2023, pp. 1737–1749, doi: 10.1109/ICSE48619.2023.00149.

[29] J. Wang et al., “LogExpert: Log-based recommended resolutions generation using large language model,” in *Proc. ICSE-NIER*, 2024, pp. 42–46, doi: 10.1145/3639476.3639773.

[30] P. Khlaisamniang, P. Khomduean, K. Saetan, and S. Wonglapsuwan, “Generative AI for self-healing systems,” in *Proc. Int. Symp. Artificial Intelligence and Natural Language Processing*, 2023, doi: 10.1109/iSAI-NLP60301.2023.10354608.

[31] D. Chaudhary et al., “Developing a Llama-based chatbot for CI/CD question answering: A case study at Ericsson,” in *Proc. IEEE Int. Conf. Software Maintenance and Evolution*, 2024, pp. 707–718, doi: 10.1109/ICSME58944.2024.00075.

[32] C. E. Brandt, A. Panichella, A. Zaidman, and M. Beller, “LogChunks: A data set for build log analysis,” in *Proc. Int. Conf. Mining Software Repositories*, 2020, pp. 583–587, doi: 10.1145/3379597.3387485.

[33] R. Mahindru, H. Kumar, and S. Bansal, “Log anomaly to resolution: AI based proactive incident remediation,” in *Proc. ASE*, 2021, pp. 1353–1357, doi: 10.1109/ASE51524.2021.9678815.

[34] L. Yang et al., “Semi-supervised log-based anomaly detection via probabilistic label estimation,” in *Proc. ICSE*, 2021, pp. 1448–1460, doi: 10.1109/ICSE43902.2021.00130.

[35] X. Zhang et al., “A survey of AIOps for failure management in the era of large language models,” arXiv:2406.11213, 2024.

[36] F. Hadadi, Q. Xu, D. Bianculli, and L. Briand, “LLM meets ML: Data-efficient anomaly detection on unseen unstable logs,” arXiv:2406.07467, 2024.

[37] Y. Guan et al., “LogLLM: Log-based anomaly detection using large language models,” arXiv:2411.08561, 2024.

[38] “ServiceAnomaly: An anomaly detection approach in microservices using distributed traces and profiling metrics,” *Journal of Systems and Software*, vol. 209, art. 111917, 2024, doi: 10.1016/j.jss.2023.111917.

[39] “Anomaly detection in microservice environments using distributed tracing data analysis and NLP,” *Journal of Cloud Computing*, vol. 11, art. 25, 2022, doi: 10.1186/s13677-022-00296-4.

[40] OpenTelemetry, “OpenTelemetry Demo (Astronomy Shop),” 2026. [Online]. Available: https://github.com/open-telemetry/opentelemetry-demo

[41] Prometheus Authors, “Prometheus monitoring system and time-series database,” 2026. [Online]. Available: https://prometheus.io

[42] Jaeger Authors, “Jaeger: open-source distributed tracing,” 2026. [Online]. Available: https://www.jaegertracing.io

[43] LogPAI, “Drain3: A log template mining library,” 2026. [Online]. Available: https://github.com/logpai/Drain3

---

# APPENDIX A — FUSION AND THRESHOLD CONFIGURATION

```yaml
fusion:
  weights:
    trace_leaf: 5.0
    metric_oom: 6.0
    metric_alert: 3.0
    log_novel: 2.5
    log_snippet: 1.0
  graph:
    caller_dampening: 0.60
    callee_boost: 2.0
    leaf_depth_boost: 2.0
  consensus:
    two_modalities_multiplier: 1.35
    three_modalities_multiplier: 1.75

metrics:
  thresholds:
    z_threshold: 3.0
    oom_slope_bytes_per_sec: 50000.0
    urgent_oom_window_sec: 180.0
    max_alerts: 10
    max_metric_tokens: 500

prompt:
  max_total_tokens: 2400
  system_prompt_overhead: 300
  fixed_overhead: 120
  trace_pool_fraction: 0.45
  metric_pool_fraction: 0.35
```

The weights are engineering choices, not learned parameters. They are externalised so that an ablation or a re-calibration can change them without touching the fusion code.

---

# APPENDIX B — REPRODUCTION PROTOCOL

```bash
# 1. Environment
python -m venv .venv
.venv/bin/pip install -e .

# 2. Configure secrets through .env only (never in source)
cp .env.example .env          # add GEMINI_API_KEY only for live LLM runs

# 3. Unit and integration tests
.venv/bin/pytest tests/ -q    # expected: 56 passed

# 4. Download the benchmark (239 complete tri-modal cases)
python scripts/download_rcaeval.py --dry-run
python scripts/download_rcaeval.py

# 5. Reproduce the four-way ablation on RE2-OB
python -m src.pipeline.orchestrator \
  --suite RE2-OB \
  --modes logs-only logs-metrics logs-traces fusion \
  --output-dir results

# 6. Verify invariants (DAG integrity, prompt budget, anonymisation)
python scripts/verify_pipeline.py

# 7. Inspect one case without cache
python scripts/analyze.py --case-id re2ob_checkoutservice_cpu_1 --mode fusion --verbose

# 8. Launch the dashboard
uvicorn src.api.app:app --port 8000
```

**Reporting rules for future runs.** (i) State the engine type (`TELEMETRY_RAG_LOCAL` or live Gemini) next to every accuracy table. (ii) State the suite and the number of cases. (iii) Regenerate artifacts when the prompt or sampling code changes, and stamp the code revision in each artifact. (iv) Report category accuracy and the EC-2 collapse alongside Top@1, not instead of it. (v) Do not compare numbers across datasets as if they were produced under the same protocol.
