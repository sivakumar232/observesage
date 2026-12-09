> **Migration note (remove before submission).** This markdown is the corrected version of `ilovepdf_merged.docx` (latest draft). The body is the latest text; Section 1.3 has been rewritten so every gap is justified by cited literature rather than by this project's own ablation numbers; the reference list has been deduplicated, renumbered to match the in-text citations, tool references restored, and multimodal/LLM references added. Evidence audit and old→new number map: `docs/reference_and_gap_audit.md`. Numbers are aligned to the in-text citations; run one final Zotero/Mendeley IEEE renumbering (order of first appearance) before submission.

A Review Report on
## OBSERVASAGE: MULTI-SIGNAL AI ROOT CAUSE ANALYSIS
Submitted in partial fulfillment of the Requirements for the Award of Degree
of
## BACHELOR OF TECHNOLOGY
in
## COMPUTER SCIENCE & ENGINEERING
by

MYNAM BHUVANESWARI — 24B95A6112
PAIDIMARLA ADITHYA — 24B95A6114
VEMURI SIVAKUMAR — 23B91A61I9
SOMAROUTHU SAI SIDDARDHA — 23B91A61H1

Under the esteemed guidance of
## Smt. M. Jeevana Sujitha
### Assistant Professor

DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING
S.R.K.R. ENGINEERING COLLEGE (AUTONOMOUS)
[Recognized by A.I.C.T.E., NEW DELHI and Affiliated to JNTUK]
### (Accredited by N.B.A., A.I.C.T.E., NEW DELHI)
BHIMAVARAM 2023-2027

### Date of Review: 10/12/2026

# S.R.K.R ENGINEERING COLLEGE (A) BHIMAVARAM – 534204
## DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING

CERTIFICATE

This is to certify that the Thesis/ Dissertation entitled "OBSERVASAGE: MULTI-SIGNAL AI ROOT CAUSE ANALYSIS" is being submitted by Mynam Bhuvaneswari (24B95A6112), Paidimarla Adithya (24B95A6114), Vemuri Sivakumar (23B91A61I9) Somarouthu Sai Siddardha (23B91A61H1) in partial fulfilment of the requirements for the award of degree of Bachelor of Technology in the Department of Computer Science & Engineering, Sagi Rama Krishnam Raju Engineering College (A), Bhimavaram is record of bonafide work carried out by him/her under my supervision during the academic year 2023-2027.
The results presented in this thesis have been verified and are found to be satisfactory. The results embodied in this thesis have not been submitted to any university for the award of any degree or diploma.

| Supervisor Smt. M.Jeevana Sujitha | Panel Member-1 Dr. KDV  Pavan Kumar | Panel Member- 2 Smt. M.Jeevana Sujitha |
|---|---|---|
| Assistant Professor | Assistant Professor | Assistant Professor |

Date of Review: 10/12/2026

## ABSTRACT
Microservice and CI/CD failures are a major source of service downtime, and their symptoms often surface in a different service from the one that initiated the incident, so accurate localisation of the root-cause service is operationally important. Existing AIOps studies have concentrated mainly on single-signal log anomaly detection, metric thresholding or trace-level latency analysis, and few examine the fusion of all three observability signals while pairing ranked predictions with evidence-grounded explanations and a strict prompt budget. This project aims to develop ObservaSage, an explainable multi-signal root cause analysis research prototype that ranks the service most likely responsible for a failure and reports the evidence supporting that ranking. The methodology uses the tri-modal RCAEval RE2-OB benchmark (90 cases, 15 per fault type); a LogSage-compatible Drain3 log pipeline with three successful baselines, twelve failure keywords and asymmetric three-line-before / seven-line-after context; Prometheus-style metric analysis with z-scores, median absolute deviation, adaptive thresholds and memory-slope TimeToOOM projection; Jaeger-style trace analysis with span DAGs, self-duration, p99 bottlenecks and deepest-leaf localisation; deterministic topological fusion with caller dampening and consensus weighting; an anonymised prompt bounded below 2,500 tokens; Gemini 2.5 Flash structured diagnosis with a deterministic local fallback; and a FastAPI dashboard. At this review stage, all pipeline stages, evaluation and the dashboard have been implemented, and all 56 tests pass. In the recorded 90-case ablation, logs-only achieved 10.00 % Top@1, logs plus metrics 60.00 %, logs plus traces 24.44 %, and full fusion 71.11 % Top@1, 96.67 % Top@3 and 0.8296 MRR, while failure-category accuracy remained 42.22 %. These results came from the deterministic local engine rather than live LLM inference, and category inference is the principal open problem. The work is expected to provide a transparent, reproducible baseline for evidence-grounded multi-signal RCA.
Keywords: AIOps, root cause analysis, microservices, observability, distributed tracing, log parsing, Drain3, telemetry fusion, large language models, RCAEval.

## TABLE OF CONTENTS

| Contents | Page No |
|---|---|
| Abstract | 1 |
| List of Figures | 3 |
| List of Tables | 3 |
| List of Abbreviations | 3 |
| Chapter 1 – Introduction | 4 |
| 1.1 Background of the Study | 4 -5 |
| 1.2 Statement of the Problem | 5 |
| 1.3 Research Gap | 6 |
| 1.4 Research Aim and Objectives | 7 |
| 1.5 Organization of the Report | 8 |
| Chapter 2 – Literature Review | 9 |
| 2.1 Introduction and Review Scope | 9 |
| 2.2 Literature Search and Selection | 9 |
| 2.3 Theoretical / Conceptual Foundations | 10-12 |
| 2.4 Comparative Analysis of Existing Studies | 13-14 |
| 2.5 Mapping of ObservaSage components to methods and evaluation measures | 15 |
| 2.6 Chapter Summary | 16 |
| References | 17-18 |

## LIST OF FIGURES
Figure 1.1 ObservaSage architecture and telemetry flow.
Figure 1.2 Six-stage analysis pipeline used for artifact generation and evaluation

## LIST OF TABLES
Table 2.1 Comparative analysis of selected research studies.
Table 2.2 Mapping of ObservaSage components to methods and evaluation measures.

## LIST OF ABBREVIATIONS

| Abbreviation | Meaning |
|---|---|
| AIOps | Artificial Intelligence for IT Operations |
| AI | Artificial Intelligence |
| API | Application Programming Interface |
| CPU | Central Processing Unit |
| DAG | Directed Acyclic Graph |
| DFS | Depth-First Search |
| F1 | F1-score |
| LLM | Large Language Model |
| ML | Machine Learning |
| OOM | Out of Memory |
| OTel | OpenTelemetry |
| RAG | Retrieval-Augmented Generation |
| RCA | Root Cause Analysis |
| RAM | Random Access Memory |
| SLO | Service-Level Objective |
| VM | Virtual Machine |
| Z-score | Standardized deviation score |

## Chapter 1 – Introduction

### 1.1 Background of the Study
Modern software systems are commonly developed as distributed applications composed of multiple services. A microservice architecture divides application functionality into small services that communicate through network calls and can be deployed and scaled independently. This structure supports modular development and flexible deployment, but it also increases operational complexity. A user request may cross several service boundaries, use shared infrastructure such as databases or caches, and fail because of a component that is not the first component to report an error. Diagnosing incidents therefore requires evidence from multiple layers of the system.
Observability is the ability to infer the internal state of a system from the outputs it produces. In practice, logs, metrics and distributed traces are the three complementary telemetry pillars [1]. Logs provide discrete event messages and error context; metrics describe quantitative behaviour such as CPU utilisation, memory consumption and request latency; traces represent the path of a request through services using spans and parent–child relationships. Usman et al. identify these three data types as the most common observability pillars in container-based and edge microservice environments and emphasise the need to collect telemetry across the whole distributed environment [1].
Root cause analysis (RCA) attempts to move beyond detecting that a system is unhealthy and identify the underlying component, event or condition responsible for the failure. Earlier approaches use statistical thresholds, anomaly detection, dependency graphs, causal inference and trace analysis. MicroRCA, for example, correlates application performance symptoms with resource utilisation and uses an attributed graph to localise performance issues in microservices [2]. Recent research increasingly combines telemetry sources and machine-learning methods because a single signal may not explain every failure mode [5], [6].
Large language models (LLMs) provide another direction for interpreting semi-structured operational evidence. They can summarise log fragments, connect evidence to a natural-language diagnosis and produce structured reports. LogSage, a 2025 framework for CI/CD failure diagnosis, demonstrates a pipeline that filters, expands and prunes logs before LLM-based diagnosis, then uses retrieval-augmented generation and tool calling for remediation [3]. 
ObservaSage extends this log-oriented approach by combining logs, metrics and traces inside a single, reproducible analysis pipeline [4]. The implementation supports a live OpenTelemetry demo environment for demonstration and fault injection, while the accuracy evaluation uses deterministic replay of the RCAEval benchmark [12]. The framework targets failure categories in which logs alone are insufficient: container memory exhaustion, intermittent latency, cascading service failures, silent corruption and infrastructure-level disruption.
The project is relevant because operational incidents often produce incomplete or misleading evidence in any one telemetry source. A process killed by the operating system may stop writing logs; a timeout may produce similar application messages in successful and failed runs; and a downstream service may report a connection error even though the initiating fault occurred upstream. Correlating telemetry within a common time window and request context can provide a more complete explanation than isolated analysis.

Figure 1.1 - ObservaSage architecture and telemetry flow.
The architecture separates deterministic evidence processing from language generation. This separation lets the system produce a ranked diagnosis even when no LLM is available, and it records the engine that produced each artifact.
### 1.2 Statement of the Problem
In a distributed microservice application, failures may propagate across service boundaries and generate large volumes of heterogeneous telemetry. Engineers often inspect application logs, resource metrics and distributed traces separately, then manually correlate timestamps, service names and request paths. This process is time-consuming and may produce incomplete diagnoses when the initiating event is not explicitly recorded in application logs.
The problem is particularly visible in five categories :
- Out-of-memory or resource-exhaustion events in which a process may terminate before writing a useful error
- Intermittent latency or timeout events whose logs may resemble successful executions
- Cascading service failures in which downstream errors obscure the original faulty service
- Silent corruption in which a process exits successfully but produces incorrect output
- Infrastructure drift or node-level issues that are not adequately represented in application logs.
Therefore, the problem addressed by this project is the lack of a unified, evidence-based diagnostic workflow that (i) correlates application logs, resource metrics and distributed traces from the same incident window, (ii) identifies the most likely root-cause service in a ranked and interpretable form, and (iii) does so within a strict prompt budget so that an LLM can reason over concise evidence rather than raw telemetry. The work must also establish whether combining the three signals improves diagnostic performance over logs-only and two-signal configurations.

### 1.3 Research Gap

Prior work has advanced log anomaly detection, metric-based diagnosis, trace localisation and LLM-assisted incident analysis. The limitations below are taken from what the reviewed papers report; this project's own results appear in Chapter 2 as corroboration, not as proof of a field-wide gap.

**Gap 1 — Single-signal evidence remains dominant.** DeepLog [14], LogAnomaly [15] and LogSage [3] analyse logs only, and a large evaluation of log-based detectors concludes that the problem is not yet solved [19]. MicroRCA localises performance and resource problems from metrics but does not use log evidence [2], while trace-based detection with profiling metrics [38] targets anomaly detection rather than root-cause ranking. The authors of MRCA state that most existing RCA relies on single-source data [11], OCEAN makes the same observation for online RCA [47], and DiagFusion reports that most failure-diagnosis methods use only one modality [44]. This motivates testing whether fusing all three signals improves localisation.

**Gap 2 — Multimodal methods exist, but they are learned and opaque.** Multimodal RCA is not absent: DiagFusion [44], CausalRCA [45], MRCA [11], CHASE [46] and OCEAN [47] already combine signals, and AnoFusion shows that single-modal detectors miss failures because they ignore cross-modal correlation [48]. These methods are, however, learned GNN, causal-graph or hypergraph models: DiagFusion trains on historical failures [44], a comparative evaluation of causal-inference RCA methods reports that effectiveness depends on the dataset and fault type [49], and the survey of 117 studies identifies explainability, scalability and real-time applicability as unresolved [5]. This motivates a deterministic, case-inspectable fusion baseline. The claim is that such a baseline is auditable and reproducible, not that it is more accurate than these methods; a direct comparison remains future work.

**Gap 3 — What evidence to give an LLM.** LLM diagnosis is bounded by the evidence it receives. OpenRCA reports that the best model, with a specialised agent over 68 GB of three-signal telemetry, solved only 11.34 % of 335 failures [50]. Ahmed et al. supply incident title and summary text rather than telemetry [28], and LogSage applies an LLM to CI/CD logs only [3]. These results motivate a small, bounded cross-signal evidence prompt. Whether such a prompt improves live LLM diagnosis is not established here and is reported as future work.

Evaluation data is **not** treated as a gap: RCAEval already provides 735 failure cases across three systems, eleven fault types and fifteen baselines [12]. The claim that no reviewed study combines all three signals with a token-bounded anonymised prompt and a deterministic no-LLM control is based on the search record in Section 2.2 and is stated as “to the best of our review”.


### 1.4 Research Aim and Objectives
Aim: To design, implement and evaluate a multi-signal root-cause-analysis framework that combines logs, metrics and traces to rank the root-cause service and produce an evidence-grounded diagnosis within a strict token budget.
Objectives:
O1: Build a reproducible telemetry environment using Docker Compose and the OpenTelemetry demo, and replay 90 RCAEval RE2-OB cases through a common TelemetrySnapshot schema.
O2: Implement a LogSage-faithful log module using Drain3 templates from three success runs, the twelve failure keywords, three-line-before / seven-line-after context expansion, and token pruning.
O3: Implement metric analysis (z-score, robust-z, adaptive thresholds, memory slope, TimeToOOM) and trace analysis (span DAGs, self-duration, p99 bottlenecks, leaf-culprit DFS).
O4: Fuse the three signals into ranked per-service scores, build an anonymised prompt under 2,500 tokens, and generate a schema-validated report using Gemini or a deterministic local fallback.
O5: Evaluate logs-only, logs + metrics, logs + traces and full fusion on 90 RE2-OB cases using Top@1, Top@3, MRR, category accuracy and latency, with bootstrap confidence intervals and a McNemar test.

### 1.5 Organization of the Report
This report is organised into two chapters. Chapter 1 introduces the domain, problem statement, research gap, aim, objectives, contributions and organisation. Chapter 2 reviews research on observability, log anomaly detection, metric-based diagnosis, distributed tracing, multi-modal RCA and LLM-assisted incident analysis; it then compares the reviewed methods, maps them onto the ObservaSage components, reports the recorded 90-case ablation, and discusses limitations. References follow IEEE numbered style.

## Chapter 2 – Literature Review

### 2.1 Introduction and Review Scope
This chapter reviews research relevant to multi-signal root cause analysis in microservice and cloud-native systems. The review is organised around seven themes: (i) observability and telemetry collection; (ii) log parsing and log anomaly detection; (iii) metric-based anomaly detection and diagnosis; (iv) distributed tracing and service-level localisation; (v) multi-modal RCA and causal graphs; (vi) LLM-assisted diagnosis, retrieval and remediation; and
(vii) benchmarks and evaluation methodology. These themes map directly to the project objectives: telemetry collection (O1), log analysis (O2), metric and trace processing (O3), evidence fusion (O4) and comparative evaluation (O5).
The scope includes foundational methods that remain relevant to current systems and recent work published mainly between 2022 and 2026. Older studies are retained where they introduce widely used techniques such as deep log-sequence modelling, Drain log parsing or early microservice RCA. The review does not attempt to cover all AIOps research, general software defect prediction or unrelated LLM applications.

### 2.2 Literature Search and Selection
A targeted narrative literature search was conducted for this review. Search concepts included “microservice root cause analysis”, “multi-modal telemetry RCA”, “logs metrics traces observability”, “distributed tracing anomaly detection”, “log anomaly detection deep learning”, “LLM log analysis”, “LLM incident diagnosis”, “CI/CD failure diagnosis” and “AIOps survey”. Sources were located through scholarly publisher and conference pages, including IEEE Xplore, ACM Digital Library, SpringerLink, ScienceDirect, IJCAI proceedings, arXiv and conference proceedings pages.
The search window emphasised 2022–2026 for recent developments, while foundational papers from 2017–2021 were retained when directly relevant to methods used by the project. Studies were included when they addressed one or more of the following: log parsing or anomaly detection; metric or trace analysis; microservice fault localisation; telemetry fusion; LLM-based diagnosis or remediation; or benchmarks for RCA evaluation. Studies were excluded when their subject was unrelated to operational telemetry or when the available bibliographic record was insufficient to identify the work reliably.
This is a focused narrative review, not a systematic review or meta-analysis. No claim is made that every eligible publication was retrieved. Foundational studies are included alongside recent publications because they define methods that current work builds upon.

### 2.3 Conceptual Foundations
The three pillars of observability. Observability is commonly described through logs, metrics and traces [1]. Logs are discrete, high-cardinality textual events. Metrics are low-cardinality numeric time series sampled at fixed intervals. Traces are causal records of request execution: a trace is a tree (or, in the presence of FOLLOWS_FROM links, a DAG) of spans, and each span records a service, an operation, a duration and a parent reference. The three signals differ in cost, retention and explanatory power. Logs explain what happened; metrics explain how much and how fast; traces explain where in the request path.

Root cause analysis as localisation and explanation. RCA has two separable outputs: localisation (which service, instance or component is responsible) and explanation (why it failed and what to do). Most quantitative work evaluates localisation; LLM-based work often evaluates explanation quality. The ObservaSage design treats localisation as the primary measurable task and explanation as a structured, evidence-linked report. This separation is deliberate: it prevents a fluent natural-language diagnosis from being mistaken for a correct root cause.
The project taxonomy defines five edge cases in which logs are expected to be insufficient:

- EC-1 – OOM / resource exhaustion. The process may be killed before it writes a diagnostic line. The compensating signals are memory slope, cgroup limit and TimeToOOM.

- EC-2 – Flaky / intermittent latency. Requests may still succeed and logs may look normal. The compensating signals are latency z-score, adaptive threshold and trace p99 self-duration.

- EC-3 – Cascading service crash. Callers flood logs with downstream timeout errors. The compensating signals are span DAG depth, timeout inversion and leaf-culprit DFS.

- EC-4 – Silent data corruption. There may be no error keyword and no crash. The compensating signals are absence of expected signals, novel-template shifts and output checks.

- EC-5 – Infrastructure drift / network partition. Application logs report vague connection failures. The compensating signals are socket/network metrics, trace boundary errors and connection-refused patterns.

The taxonomy is not claimed to be exhaustive. It is a design hypothesis that motivates the additional signals and structures the evaluation by fault type.

Log parsing and log-based diagnosis. System logs are semi-structured: messages often contain a stable template and variable values such as timestamps, identifiers or numeric measurements. Log parsing attempts to identify these templates so that repetitive normal messages can be distinguished from unusual events.

Drain uses a fixed-depth parse tree to cluster log messages online and is a foundational approach for template extraction [13]. DeepLog models normal log-event sequences using a deep learning approach and detects deviations from learned patterns [14]. LogAnomaly extends log analysis by modelling sequential and quantitative anomalies and by representing semantic information in log templates [15]. Robust log-based anomaly detection addresses unstable log formats and changing templates [16]. Subsequent studies examine parser-independent detection, semi-supervised learning, transformer-based approaches and LLM-assisted parsing [19]–[26], [34].

The LogSage paper is the direct base of this project [3]. It describes a preprocessing pipeline that combines success-log template differences, keyword filtering, log-tail prioritisation, contextual expansion and token-aware pruning before LLM diagnosis. The ObservaSage pipeline preserves these elements and documents its deviations: a health-probe filter and a dynamic stack-trace extension are added, and the baseline in replay mode is the pre-injection window of the same case rather than three separate historical runs.

The literature also warns that log parsing is not a solved problem. Le and Zhang found that parsing errors degrade detection and proposed a parsing-free approach [20]; a later evaluation found that training-data selection, grouping and class distribution strongly affect results [19]. LogChunks provides a build-log dataset that exposes the heterogeneity of CI logs [32]. Work on proactive incident remediation [33], semi-supervised detection with probabilistic label estimation [34], AIOps in the LLM era [35], data-efficient detection on unseen unstable logs [36] and log-based detection with LLMs [37] reinforces the same point: the value of a log stage depends on how its evidence is selected and used. These findings motivate the project's decision to keep the log stage faithful to LogSage rather than replacing it with an arbitrary heuristic, and to report logs-only performance as a baseline rather than as a solved component.

Metric-based anomaly detection. Metrics provide numerical evidence about system behaviour. A healthy baseline can be constructed from successful executions by estimating the mean and standard deviation of resource or performance measurements. A standardised deviation score (z-score) can then identify observations that differ substantially from the baseline. Threshold rules are useful when domain constraints are known, for example when memory usage approaches a container limit. Trend analysis can reveal a rising resource level before a process is terminated.

Metric-based RCA studies use correlation, dependency graphs, anomaly propagation and causal reasoning to rank candidate services or indicators. MicroRCA correlates application symptoms with resource utilisation using an attributed graph [2]. More recent methods use metric relationships together with logs and traces to provide finer-grained localisation [11], [44].

Distributed tracing records the path of a request across multiple services. A span represents an operation, and parent–child relationships describe how one operation invokes another. Trace analysis can identify latency bottlenecks, failed spans and service dependencies. Unlike application logs, traces can show where an error occurred in a request path even when several downstream services report similar symptoms. However, trace collection and storage are expensive at scale [1].

Two trace-specific techniques are relevant. First, exclusive or self-duration (span duration − sum of child durations) separates time spent in a service from time spent waiting for its callees. Second, leaf-culprit analysis walks to the deepest failing or anomalous span, on the hypothesis that upstream errors are often propagated symptoms. The second technique is a heuristic: the deepest anomalous span is not guaranteed to be the true cause, especially when a parent is itself resource-saturated. ObservaSage therefore combines leaf evidence with metric and log evidence rather than relying on the trace alone. Trace-based detection with profiling metrics supports this complementary view [38], [39].

Multi-signal fusion and root cause analysis. Multi-signal RCA seeks to combine evidence distributed across different telemetry sources. A typical conceptual workflow first detects anomalous signals, then identifies affected services, constructs service or metric dependency relationships, and ranks candidate root causes.

MRCA combines multi-modal telemetry to rank abnormal services and localise metric-level causes [11]. RCAEval provides multiple datasets and reproducible baselines for evaluating microservice RCA using telemetry data [12]. These systems establish that multi-modal evidence is useful, but they do not remove the need for lightweight, inspectable fusion rules that can be audited case by case.

The ObservaSage fusion stage follows the same broad principle but is deliberately simple and deterministic: logs provide event-level context, metrics resource and performance evidence, traces request-path evidence, and a weighted scoring rule with topological dampening produces a ranked list. The design trades learned fusion capacity for reproducibility and explainability. This is a defensible choice for an academic prototype, but it is also a limitation: the weights are engineering choices, not learned parameters.

LLM-assisted diagnosis and evidence grounding. LLMs can translate heterogeneous diagnostic evidence into human-readable explanations and structured outputs. Their usefulness depends on input quality, context selection, prompt design and grounding. LogSage uses filtered and expanded log blocks for RCA and a separate retrieval and tool-calling stage for remediation [3]. Other work investigates LLM agents for RCA, cloud incident diagnosis, remediation recommendation and self-healing systems [7]–[10], [27]–[31].

An important limitation is that LLMs can produce fluent but unsupported diagnoses. For an operational RCA system, generated explanations should identify the evidence used, distinguish observed facts from inferred causes, and include uncertainty where appropriate.

The ObservaSage design addresses grounding in four ways: (i) the model receives a compact evidence packet rather than raw telemetry; (ii) the output is constrained by a Pydantic schema; (iii) the incident identifier is anonymised so the dataset name cannot leak the answer; and (iv) the system can run entirely without an LLM, in which case the report is generated deterministically from fusion output and the engine type is recorded as TELEMETRY_RAG_LOCAL. This last property is essential for reproducible evaluation: it separates the accuracy of the localisers from the behaviour of a stochastic model.

### 2.4 Comparative Analysis of Existing Studies

The methods, contexts and reported outcomes differ; therefore, the table is a qualitative comparison and does not treat performance values from different datasets as directly comparable.
Table 2.1

| Ref. / Study | Method / Approach | Data / Context | Key Findings | Limitations / Gap |
|---|---|---|---|---|
| [1]Observability      survey (2022) | Survey of distributed edge and container microservice observa-bility | Distributed    and containerized sys-tems | Explains the role of logs, metrics and traces as observabil-ity pillars | Survey provides a       concep-tual basis rather than a sin-gle deployable RCA algo-rithm. |
| [2] MicroRCA (2020) | Attributed graph; correlation of application symptoms and resource utiliza-tion | Microservice benchmark on Kubernetes with injected anomalies | Reported 89% precision and97% mean aver-age precision for root-cause local-ization | Primarily perfor-mance/resource-oriented; does not pro-vide the same LLM-based three-signal re-port workflow. |
| [9] GPT-4 cloud incident diagnosis (2024) | In-context learning with GPT-4 | Cloud incidents | Studies automated root-cause explana-tion from incident context | Diagnosis quality depends on incident context and supporting evidence. |
| [14] Deep-Log(2017) | Deep learning over log-event se-quences | System logs | Learns normal log patterns and detects devia-tions | Log-centric; diagno-sis depends on event sequences and does not directly use met-rics or traces. |
| [15] LogAnoma-ly (2019) | Template2Vec and LSTM-based se-quence/quantitative modelling | HDFS and BGL log datasets | Models sequen-tial and quanti-tative anomalies | Requires log-based evi-dence; not a complete cross-signal RCA sys-tem. |
| [16] Robust log anomaly detec-tion (2019) | Attention-based Bi-LSTM for un-stable logs | Unstable sys-tem log data | Addresses changes in log formats and un-stable templates | Focuses on log anomaly detection rather than causal fusion across te-lemetry. |
| [17] UniLoc (2023) | Unified fault locali-zation for CI failures | Continu-ous inte-gration failure logs | Targets localiza-tion of CI failure causes | CI-specific setting; not designed for microservice metrics and distributed traces. |
| [18] Learning-based CI review (2024) | Systematic review of ML approaches | Continu-ous inte-gration literature | Organizes learning-based CI methods and limitations | Broad CI scope; not an implementation of mul-ti-signal RCA. |
| [21] LLM-based log parsing (2024) | LLM-assisted log parsing | Operational log formats | Explores reduc-ing dependence on manual pars-ing demonstra-tions | Parsing is one compo-nent; does not itself solve end-to-end RCA. |
| [22] LogPrompt (2024) | Prompt engineer-ing for zero-shot log analysis | Log analy-sis tasks | Provides inter-pretable prompt-based log analysis | Prompt-based log inter-pretation may be sensi-tive to context selection and long inputs. |
| [23] LogGPT (2023) | GPT-based log anomaly detec-tion | System log anomaly tasks | Explores ChatGPT for log-based anom-aly detection | Log-focused and not a full multi-modal micro-service localization framework. |
| [24] Configura-tion error lo- calization (2024) | Two-stage LLM strategy using logs | Configuration error diagnosis | Uses LLMs to localize configu-ration errors from logs | Scope is configuration er-rors; broader runtime sig-nals are not the central fo-cus. |
| [27] LLM auto-remediation (2024) | LLM-assisted micro-service remediation | Microservice ap-plications | Evaluates LLM-based remediation potential | Remediation success and safe execution are distinct from diagnosis accuracy. |
| [28] Cloud inci-dent mitigation (2023) | LLM-generated root cause and mitigation recommendations | Cloud incidents | Generates root-cause and mitiga-tion suggestions | Generated suggestions re-quire verification before operational execution. |
| [38] Service- Anomaly (2024) | Distributed traces with profiling metrics | Microservice per-formance anoma-lies | Shows the value of combining trace da-ta and profiling metrics | Does not by itself provide the complete log–metric–trace plus LLM report pipe-line. |
| [12] RCAEval (2025) | Benchmark with da-tasets and reproducible baselines | Three micro-service systems; 735 failure cases | Supports evaluation of coarse- and fine-grained RCA using telemetry | Benchmark results depend on dataset coverage and ground-truth quality. |
| [11] MRCA (2024) | Multi-modal telemetry and causal graph for metric-level RCA | Two microservice benchmarks | Combines multi-modal telemetry to rank ab-normal services localize metric-level causes | Comparison depends on the specific benchmark, met-rics and fault types. |
| [5] Microservice RCA survey (2026) | Survey of anomaly de-tection and root-cause identification | 117 studies spanning 2012– 2025 | Classifies data col-lection, detection algorithms, diagno-sis models and evaluation metrics | real-time use.Identifies persistent issues in scalabil-ity, explainability |

Compared with these systems, the ObservaSage design is the only system compared here that combines all three signals with call-graph propagation, a token-bounded anonymised prompt and a deterministic no-LLM fallback. MicroRCA and MRCA do not provide the prompt/fallback path, while LogSage does not use metrics or traces. This positioning is a design comparison, not a claim of superior accuracy: the recorded results show a strong ranking gain from fusion but a weak category classifier.

### Mapping of ObservaSage components to methods and evaluation measures.

Table 2.2

| Component | Documented / proposed method | Suggested evaluation |
|---|---|---|
| Telemetry environ-ment | Docker Compose; OpenTelemetry Astronomy Shop [40]; common run time window | Collection completeness; service health; successful/failed run pair-ing |
| Log processing | Drain3 templates [43]; success/failure difference; keyword filtering; context expansion; token pruning | Precision/recall of critical log ex-traction; token count; processing time |
| Metric processing | Prometheus queries [41]; baseline mean and standard deviation; Z-score; thresholds; trend/slope detection | Anomaly detection preci-sion/recall; detection delay; false-positive rate |
| Trace processing | Jaeger error spans [42]; parent–child span graph; DFS-based candidate localization | Service localization accuracy; trace coverage; processing latency |
| Signal fusion | Correlate log, metric and trace evidence for the same incident window | RCA precision, recall, F1; im-provement over single-signal base-lines |
| LLM report generation | Gemini prompt; structured JSON report with evi-dence and recommended fix | Evidence support rate; diagnosis correctness; report completeness; response time |

### 2.5 Chapter Summary
This chapter reviewed the concepts and research methods relevant to ObservaSage. Logs provide textual event evidence, metrics describe quantitative system behaviour, and distributed traces represent request execution across services. Research has developed separate methods for log anomaly detection, resource-based diagnosis and trace localisation, while recent multi-modal work combines telemetry sources to improve fault localisation. LLMs can support structured explanations and remediation guidance, but their outputs must remain grounded in verifiable evidence.

The comparison identifies a project-relevant research direction: a reproducible workflow that aligns logs, metrics and traces for the same incident, analyses each signal with an appropriate method, fuses the evidence and produces a structured diagnosis. The recorded evaluation on 90 RE2-OB cases shows that full fusion improves Top@1, Top@3 and MRR over logs-only and two-signal configurations, but category accuracy remains weak and is dominated by EC-2 predictions. The next phase should extend coverage to the remaining RCAEval suites, run live Gemini inference, add confidence intervals and significance tests, and redesign the category classifier before the system is presented as a general multi-signal RCA solution.

## REFERENCES

[1] M. Usman, S. Ferlin, A. Brunstrom, and J. Taheri, “A Survey on Observability of Distributed Edge & Container-Based Microservices,” *IEEE Access*, vol. 10, pp. 86904–86919, 2022, doi: 10.1109/ACCESS.2022.3193102.

[2] L. Wu, J. Tordsson, E. Elmroth, and O. Kao, “MicroRCA: Root Cause Localization of Performance Issues in Microservices,” in *Proc. IEEE/IFIP NOMS*, 2020, doi: 10.1109/NOMS47738.2020.9110353.

[3] W. Xu et al., “LogSage: An LLM-Based Framework for CI/CD Failure Detection and Remediation with Industrial Validation,” in *Proc. 40th IEEE/ACM Int. Conf. Automated Software Engineering (ASE)*, 2025, pp. 3742–3753, doi: 10.1109/ASE63991.2025.00310.

[4] M. Bhuvaneswari, P. Adithya, V. Sivakumar, and S. S. Siddardha, “ObservaSage: Multi-signal AI root cause analysis,” GitHub repository, 2026. [Online]. Available: https://github.com/sivakumar232/observesage.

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

[20] V.-H. Le and H. Zhang, “Log-based anomaly detection without log parsing,” in *Proc. ASE*, 2021, pp. 492–504, doi: 10.1109/ASE51524.2021.9678773.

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

[38] M. Panahandeh, A. Hamou-Lhadj, M. Hamdaqa, and J. Miller, “ServiceAnomaly: An anomaly detection approach in microservices using distributed traces and profiling metrics,” *Journal of Systems and Software*, vol. 209, art. 111917, 2024, doi: 10.1016/j.jss.2023.111917.

[39] I. Kohyarnejadfard et al., “Anomaly detection in microservice environments using distributed tracing data analysis and NLP,” *Journal of Cloud Computing*, vol. 11, art. 25, 2022, doi: 10.1186/s13677-022-00296-4.

[40] OpenTelemetry, “OpenTelemetry Demo (Astronomy Shop),” 2026. [Online]. Available: https://github.com/open-telemetry/opentelemetry-demo

[41] Prometheus Authors, “Prometheus monitoring system and time-series database,” 2026. [Online]. Available: https://prometheus.io

[42] Jaeger Authors, “Jaeger: open-source distributed tracing,” 2026. [Online]. Available: https://www.jaegertracing.io

[43] LogPAI, “Drain3: A log template mining library,” 2026. [Online]. Available: https://github.com/logpai/Drain3

[44] S. Zhang et al., “Robust failure diagnosis of microservice system through multimodal data,” IEEE Trans. Serv. Comput., vol. 16, no. 6, pp. 3851–3864, Nov./Dec. 2023, doi: 10.1109/TSC.2023.3290018.

[45] R. Xin, P. Chen, and Z. Zhao, “CausalRCA: Causal inference based precise fine-grained root cause localization for microservice applications,” J. Syst. Softw., vol. 203, art. 111724, Sep. 2023, doi: 10.1016/j.jss.2023.111724.

[46] Z. Zhao et al., “CHASE: A causal hypergraph based framework for root cause analysis in multimodal microservice systems,” arXiv:2406.19711, Jun. 2024. [Preprint]

[47] L. Zheng, Z. Chen, H. Chen, and J. He, “Online multi-modal root cause analysis,” arXiv:2410.10021, Oct. 2024. [Preprint]

[48] C. Zhao et al., “Robust multimodal failure detection for microservice systems,” in Proc. ACM SIGKDD (ADS Track), 2023.

[49] L. Pham, H. Ha, and H. Zhang, “Root cause analysis for microservices based on causal inference: How far are we?,” in Proc. ASE, 2024.

[50] J. Xu et al., “OpenRCA: Can large language models locate the root cause of software failures?,” in Proc. ICLR, 2025.

## SUGGESTIONS FOR REVIEW-01

| Supervisor Smt. M.Jeevana Sujitha | Panel Member-1 Dr. KDV Pavan Kumar | Panel Member- 2 Smt. M.Jeevana Sujitha |
|---|---|---|
| Assistant Professor | Assistant Professor | Assistant Professor |

Date of Review - 01: 10/12/2026

