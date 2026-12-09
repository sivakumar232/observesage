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

Microservice and CI/CD failures are a major source of service downtime, and their symptoms often surface in a different service from the one that initiated the incident, so accurate localisation of the root-cause service is operationally important. Existing AIOps studies have concentrated mainly on single-signal log anomaly detection, metric thresholding or trace-level latency analysis, and few examine the fusion of all three observability signals while pairing ranked predictions with evidence-grounded explanations and a strict prompt budget. This project aims to develop ObservaSage, an explainable multi-signal root cause analysis research prototype that ranks the service most likely responsible for a failure and reports the evidence supporting that ranking. The methodology uses the tri-modal RCAEval RE2-OB benchmark (90 cases, 15 per fault type); a LogSage-compatible Drain3 log pipeline with three successful baselines, twelve failure keywords and asymmetric three-line-before / seven-line-after context; Prometheus-style metric analysis with z-scores, median absolute deviation, adaptive thresholds and memory-slope TimeToOOM projection; Jaeger-style trace analysis with span DAGs, self-duration, p99 bottlenecks and deepest-leaf localisation; deterministic topological fusion with caller dampening and consensus weighting; an anonymised prompt bounded below 2,500 tokens; Gemini 2.5 Flash structured diagnosis with a deterministic local fallback; and a FastAPI dashboard. At this review stage, all pipeline stages, evaluation and the dashboard have been implemented, and all 56 tests pass. In the recorded 90-case ablation, logs-only achieved 10.00 % Top@1, logs plus metrics 60.00 %, logs plus traces 24.44 %, and full fusion 71.11 % Top@1, 96.67 % Top@3 and 0.8296 MRR, while failure-category accuracy remained 42.22 %. These results came from the deterministic local engine rather than live LLM inference, and category inference is the principal open problem. The work is expected to provide a transparent, reproducible baseline for evidence-grounded multi-signal RCA. It is a research prototype, has not been production-validated and is not a substitute for human site-reliability engineers.

**Keywords:** AIOps, root cause analysis, microservices, observability, distributed tracing, log parsing, Drain3, telemetry fusion, large language models, RCAEval.

---

# TABLE OF CONTENTS

> Page numbers will be assigned during typesetting. The section numbers below are the authoritative cross-references used in the text.

| Section | Title |
|---|---|
| | Abstract |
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
| 2.11 | Mapping of ObservaSage Components to Methods and Evaluation |
| 2.12 | Preliminary Evaluation |
| 2.13 | Chapter Summary |
| | References |

---

# LIST OF TABLES

| Table | Caption |
|---|---|
| Table 2.1 | Comparative analysis of selected research studies. |
| Table 2.2 | Mapping of ObservaSage components to methods and evaluation measures. |
| Table 2.3 | Overall four-way ablation results on RE2-OB. |
| Table 2.4 | Per-fault results in full-fusion mode. |
| Table 2.5 | Limitations, evidence and planned mitigation. |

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

Prior work has made progress in log anomaly detection, metric-based diagnosis, trace-based localisation and LLM-assisted incident analysis. However, the literature indicates several continuing limitations, summarised below as Gaps 1-6.

**Gap 1 – Log-only evidence.** Log-only approaches can miss failures that never produce an error line. Logs record only what the application chooses to print, so CPU throttling, memory pressure or packet loss can degrade a service without a distinctive message, and a process may terminate before flushing one. In the present study, logs-only localisation on the RE2-OB benchmark reaches only 10.00 % Top@1, and CPU and socket faults are never localised correctly from logs alone.

**Gap 2 – Metrics without the causal path.** Metrics can show that a service is unhealthy without showing where the request broke. They detect that a container is stressed but not which downstream operation propagates the resulting latency.

**Gap 3 – Traces without infrastructure context.** Traces can locate a slow or failing span without revealing the resource condition behind it. They may miss memory pressure or CPU throttling, and they are sensitive to sampling completeness and service-name normalisation.

**Gap 4 – Fragmented evaluation.** Most studies evaluate one signal or a few fault types, so it is unclear whether multi-signal diagnosis generalises. Recent benchmarks such as **RCAEval** provide reproducible multi-modal datasets [12], and **MRCA** demonstrates metric-level multi-modal diagnosis [11], but coverage remains partial.

**Gap 5 – Ungrounded LLM explanations.** A fluent diagnosis is not necessarily a grounded one. LLM-based diagnosis can generate plausible but unsupported explanations unless the prompt is grounded in concise evidence and the output is checked against the original telemetry; work on LLM-based RCA and remediation highlights both the promise and the reliability and hallucination concerns [7]–[10].

**Gap 6 – No lightweight, reproducible fusion workflow.** The field lacks a small, auditable pipeline that joins all three signals and reports honest baselines. The project-specific gap is therefore a **lightweight, reproducible fusion workflow** that (i) aligns logs, metrics and traces from the same failure window, (ii) uses each signal for the type of evidence it can actually provide, (iii) compresses that evidence into a strictly bounded, anonymised prompt, and (iv) reports its performance against single-signal and two-signal baselines without attributing LLM reasoning that did not take place.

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

This report is organised into two chapters. Chapter 1 introduces the domain, problem statement, research gap, aim and objectives, contributions and organisation. Chapter 2 reviews research on observability, log anomaly detection, metric-based diagnosis, distributed tracing, multi-modal RCA and LLM-assisted incident analysis; it then maps the reviewed methods onto the ObservaSage components, reports the preliminary 90-case evaluation, and positions the work against existing studies. References follow IEEE numbered style.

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

Compared with these systems, ObservaSage is the only one in this review that combines all three signals with call-graph propagation, a token-bounded anonymised prompt and a deterministic no-LLM fallback. MicroRCA and MRCA do not provide the prompt/fallback path, while LogSage does not use metrics or traces.

## 2.10 Synthesis and Positioning of ObservaSage

The reviewed studies indicate that log analysis is effective for identifying unusual event sequences and error messages, but log-only evidence may be inadequate when failures are silent or when the process terminates before writing a useful message. Metric-based methods provide resource and performance context, while trace-based methods reveal request paths and service dependencies. Multi-modal approaches such as MRCA demonstrate the value of combining telemetry sources, and RCAEval provides a foundation for reproducible evaluation [11], [12].

LLM-based approaches can convert evidence into readable diagnostic reports and can support remediation workflows, but their reliability depends on the quality and traceability of the supplied evidence [3], [7]–[10]. ObservaSage's contribution is therefore not simply to apply an LLM to logs. It is to:

1. correlate three signals from a shared execution window,
2. use deterministic localisation rules that can be audited,
3. provide an evidence-linked diagnosis under a strict token budget, and
4. measure the benefit of each signal on a public benchmark.

The preliminary results in Section 2.12 support the first three points and partially support the fourth: the fusion configuration improves localisation substantially over single-signal baselines, while fault-category inference remains weak. The next phase should extend the evaluation to the remaining RCAEval suites and to live LLM inference.

## 2.11 Mapping of ObservaSage Components to Methods and Evaluation

The reviewed methods map onto the project components as shown in Table 2.2. The table is a design summary; the detailed algorithms, equations and implementation notes are maintained in the project's technical documentation and source repository.

**Table 2.2 — Mapping of ObservaSage components to methods and evaluation measures.**

| Component | Method | Evaluation |
|---|---|---|
| Telemetry environment | Docker Compose and the OpenTelemetry demo [40]; deterministic RCAEval parquet replay; one shared snapshot schema | Collection completeness; service health; paired success/failure runs |
| Log processing | Drain3 [43] with `x = 3`, twelve keywords, `m = 3` / `n = 7`, 1,500-token cap | Critical-log precision/recall; token count; processing time |
| Metric processing | Prometheus [41] baseline z / robust-z, adaptive thresholds, OOM slope and TimeToOOM | Detection precision/recall; detection delay; false-positive rate |
| Trace processing | Jaeger [42] span DAG, self-duration, timeout inversion, p99 bottleneck, leaf-culprit DFS | Service-localisation accuracy; trace coverage; processing latency |
| Signal fusion | Weighted per-service scores, call-graph propagation, consensus multiplier, category and confidence rules | Top@1, Top@3, MRR; category accuracy; gain over single-signal baselines |
| Prompt and LLM | Anonymised `INC-<hash>` prompt under 2,500 tokens; Gemini structured output; deterministic local fallback | Exact token accounting; schema validity; evidence support |
| API and dashboard | FastAPI, WebSocket stage stream, PostgreSQL persistence, single-page dashboard | End-to-end latency; artifact completeness; inspectability |

Each signal is therefore handled by a method with an established literature base, while the LLM layer remains isolated behind a schema and a deterministic fallback. That isolation is what allows the localisers to be evaluated independently of a stochastic model.

## 2.12 Preliminary Evaluation

The implemented pipeline was evaluated on 90 tri-modal RE2-OB cases (15 per fault type) from RCAEval. Each case was analysed in four modes that admit progressively more signals to fusion: logs only, logs plus metrics, logs plus traces, and full fusion. All modes share the same snapshot, localisers and evaluation code; only the admitted signal set changes. The reported run used deterministic local diagnosis (`--no-llm --no-langfuse`) so that the numbers measure the pipeline rather than an external API.

**Table 2.3 — Overall four-way ablation results on RE2-OB (90 cases).**

| Mode | Signals | Cases | Top@1 | Top@3 | MRR | Category accuracy |
|---|---|:---:|:---:|:---:|:---:|:---:|
| `logs-only` | Logs | 90 | 10.00 % | 10.00 % | 0.1000 | 0.00 % |
| `logs-metrics` | Logs + metrics | 90 | 60.00 % | 93.33 % | 0.7481 | 54.44 % |
| `logs-traces` | Logs + traces | 90 | 24.44 % | 30.00 % | 0.2722 | 26.67 % |
| **`fusion`** | **Logs + metrics + traces** | **90** | **71.11 %** | **96.67 %** | **0.8296** | **42.22 %** |

Fusion gives the best Top@1, Top@3 and MRR. Metrics provide the largest single addition, traces provide less on their own, and the combination is better than either two-signal configuration. The gain from `logs-metrics` (60.00 %) to `fusion` (71.11 %) is 11.11 percentage points in Top@1 and 3.34 points in Top@3, which is consistent with the hypothesis that traces resolve a subset of cases in which resource metrics alone point at the wrong service.

**Table 2.4 — Per-fault results in full-fusion mode (15 cases per fault).**

| Fault type | Top@1 | Top@3 | MRR | Category accuracy |
|---|---:|---:|---:|---:|
| CPU | 80.00 % | 86.67 % | 0.833 | 100.00 % |
| DELAY | 73.33 % | 100.00 % | 0.856 | 100.00 % |
| DISK | 80.00 % | 100.00 % | 0.889 | 0.00 % |
| LOSS | 46.67 % | 100.00 % | 0.711 | 46.67 % |
| MEM | 60.00 % | 93.33 % | 0.756 | 6.67 % |
| SOCKET | 86.67 % | 100.00 % | 0.933 | 0.00 % |
| **Overall** | **71.11 %** | **96.67 %** | **0.830** | **42.22 %** |

The per-fault view shows where fusion succeeds and where it does not. CPU, disk and socket faults are localised above 80 % Top@1, delay at 73.33 %, and memory at 60.00 %; loss is the weak point at 46.67 % Top@1, although its Top@3 is 100 %. Category inference remains the principal weakness: CPU and delay are classified perfectly, but disk and socket are never mapped to the infrastructure category, and memory is mapped to EC-1 in only 6.67 % of cases. The result is a collapse toward EC-2, with 78 of 90 predictions assigned to that category.

Three caveats constrain these numbers. First, the reported engine is `TELEMETRY_RAG_LOCAL`, not live Gemini; the LLM path is implemented but was not the evaluated engine. Second, the category scores measure agreement with a mapping that is itself debatable for disk and loss faults. Third, the stored artifacts predate some current scoring changes, so the aggregate table must be regenerated under the current commit before its exact scores and confidence distribution are quoted as reproducible. Table 2.5 summarises the main limitations and the planned mitigation.

**Table 2.5 — Limitations, evidence and planned mitigation.**

| ID | Limitation | Evidence | Mitigation |
|---|---|---|---|
| L1 | Category collapse toward EC-2 | 78 / 90 predictions are EC-2; MEM → EC-1 in 1 / 15 | Re-weight evidence rules; use metric slope for EC-1; calibrate on a holdout |
| L2 | Confidence is not calibrated | Stored confidences 0.75–0.98, mean 0.959; current clamp is `[0.50, 0.95]` | Report Brier score and reliability curves; fit calibration on held-out cases |
| L3 | Reported engine is local, not LLM | 90 / 90 fusion CSVs are `TELEMETRY_RAG_LOCAL` | Run a labelled live-Gemini experiment and report it separately |
| L4 | Service-name aliasing | `frontendservice` vs `frontend`; `frontend-external` pseudo-service | Canonical service-name map at ingestion |
| L5 | Single-suite evaluation | 90 / 239 complete cases, RE2-OB only | Evaluate RE2-TT, RE3-OB and RE3-TT |
| L6 | Artifact provenance | Cached artifacts predate code changes; reference-case scores and confidence differ from current code | Regenerate all modes; stamp `code_commit`, config hash and prompt hash |

These results support the project direction while defining the next steps. The localisers retrieve the correct service in the top three for 96.67 % of cases, so the immediate gains lie in ranking, category inference and calibration rather than in additional evidence extraction. Extending the evaluation to the remaining RCAEval suites and to live Gemini inference is the next phase.

## 2.13 Chapter Summary

This chapter reviewed the concepts and research methods relevant to ObservaSage. Logs provide textual event evidence, metrics describe quantitative system behaviour, and distributed traces represent request execution across services. Research has developed separate methods for log anomaly detection, resource-based diagnosis and trace localisation, while recent multi-modal work combines telemetry sources to improve fault localisation. LLMs can support structured explanations and remediation guidance, but their outputs must remain grounded in verifiable evidence.

The comparison identifies a project-relevant research direction: a reproducible workflow that aligns logs, metrics and traces for the same incident, analyses each signal with an appropriate method, fuses the evidence and produces a structured diagnosis. The preliminary evaluation on 90 RE2-OB cases supports this direction: full fusion reaches 71.11 % Top@1 and 96.67 % Top@3, compared with 10.00 % Top@1 for logs alone. Category accuracy remains 42.22 %, and the recorded engine is deterministic local rather than live Gemini. These findings define the next phase: ranking and calibration, broader suite coverage, and a labelled live-LLM experiment.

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
