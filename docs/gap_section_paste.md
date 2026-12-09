# Section 1.3 — Current content and exact replacement

Source: `ilovepdf_merged.docx` (latest draft), §1.3 Research Gap.

---

## A. CURRENT CONTENT (delete this)

> Prior work has made progress in log anomaly detection, metric-based diagnosis, trace-based localisation and LLM-assisted incident analysis. However, the literature and the recorded evaluation indicate several continuing limitations, summarised below as Gaps 1–6.
>
> Gap 1 – Log-only evidence. Log-only approaches can miss failures that never produce an error line. Logs record only what the application chooses to print, so CPU throttling, memory pressure or packet loss can degrade a service without a distinctive message, and a process may terminate before flushing one. The recorded logs-only ablation reached only 10.00 % Top@1, which is consistent with this limitation.
>
> Gap 2 – Metrics without the causal path. Metrics can show that a service is unhealthy without showing where the request broke. They detect that a container is stressed but not which downstream operation propagates the resulting latency. The logs-plus-metrics configuration reached 60.00 % Top@1, but its failure-category accuracy was 54.44
>
> Gap 3 – Traces without infrastructure context. Traces can locate a slow or failing span without revealing the resource condition behind it. They may miss memory pressure or CPU throttling, and they are sensitive to sampling completeness and service-name normalisation. The logs-plus-traces configuration reached 24.44 % Top@1, showing that trace evidence alone is not a substitute for resource telemetry.
>
> Gap 4 – Fragmented evaluation. Most studies evaluate one signal or a few fault types, so it is unclear whether multi-signal diagnosis generalises. Recent benchmarks such as RCAEval provide reproducible multi-modal datasets [12], and MRCA demonstrates metric-level multi-modal diagnosis [11], but coverage remains partial. The present evaluation covers 90 RE2-OB cases; the broader corpus contains 239 tri-modal cases and 359 logs-only cases.
>
> Gap 5 – Ungrounded LLM explanations. A fluent diagnosis is not necessarily a grounded one. LLM-based diagnosis can generate plausible but unsupported explanations unless the prompt is grounded in concise evidence and the output is checked against the original telemetry; work on LLM-based RCA and remediation highlights both the promise and the reliability and hallucination concerns [7]–[10]. The recorded artifacts in this study use the deterministic local engine, so a live-LLM comparison is still required.
>
> Gap 6 – No lightweight, reproducible fusion workflow. The field lacks a small, auditable pipeline that joins all three signals and reports honest baselines. The project-specific gap is therefore a lightweight, reproducible fusion workflow that (i) aligns logs, metrics and traces from the same failure window, (ii) uses each signal for the type of evidence it can actually provide, (iii) compresses that evidence into a strictly bounded, anonymised prompt, and (iv) reports its performance against single-signal and two-signal baselines without attributing LLM reasoning that did not take place.
>
> The gap is treated as a research motivation to be tested, not as a claim that no prior multi-modal RCA system exists. MRCA and RCAEval already address multi-modal microservice diagnosis and provide important comparison points [11], [12].

**Note:** in the docx, Gap 2 is physically cut off at "54.44" — the sentence is incomplete. The replacement below removes the problem.

---

## B. REPLACEMENT (paste this)

> Prior work has advanced log anomaly detection, metric-based diagnosis, trace localisation and LLM-assisted incident analysis. The limitations below are taken from what the reviewed papers report; this project's own results appear in Chapter 2 as corroboration, not as proof of a field-wide gap.
>
> **Gap 1 – Single-signal evidence remains dominant.** DeepLog [14], LogAnomaly [15] and LogSage [3] analyse logs only, and a large evaluation of log-based detectors concludes that the problem is not yet solved [19]. MicroRCA localises performance and resource problems from metrics but does not use log evidence [2], while trace-based detection with profiling metrics [38] targets anomaly detection rather than root-cause ranking. The authors of MRCA state that most existing RCA relies on single-source data [11], OCEAN makes the same observation for online RCA [47], and DiagFusion reports that most failure-diagnosis methods use only one modality [44]. This motivates testing whether fusing all three signals improves localisation.
>
> **Gap 2 – Multimodal methods exist, but they are learned and opaque.** Multimodal RCA is not absent: DiagFusion [44], CausalRCA [45], MRCA [11], CHASE [46] and OCEAN [47] already combine signals, and AnoFusion shows that single-modal detectors miss failures because they ignore cross-modal correlation [48]. These methods are, however, learned GNN, causal-graph or hypergraph models: DiagFusion trains on historical failures [44], a comparative evaluation of causal-inference RCA methods reports that effectiveness depends on the dataset and fault type [49], and the survey of 117 studies identifies explainability, scalability and real-time applicability as unresolved [5]. This motivates a deterministic, case-inspectable fusion baseline. The claim is that such a baseline is auditable and reproducible, not that it is more accurate than these methods; a direct comparison remains future work.
>
> **Gap 3 – What evidence to give an LLM.** LLM diagnosis is bounded by the evidence it receives. OpenRCA reports that the best model, with a specialised agent over 68 GB of three-signal telemetry, solved only 11.34 % of 335 failures [50]. Ahmed et al. supply incident title and summary text rather than telemetry [28], and LogSage applies an LLM to CI/CD logs only [3]. These results motivate a small, bounded cross-signal evidence prompt. Whether such a prompt improves live LLM diagnosis is not established here and is reported as future work.
>
> Evaluation data is **not** treated as a gap: RCAEval already provides 735 failure cases across three systems, eleven fault types and fifteen baselines [12]. The claim that no reviewed study combines all three signals with a token-bounded anonymised prompt and a deterministic no-LLM control is based on the search record in Section 2.2 and is stated as "to the best of our review".

---

## C. Reference entries the replacement needs

`[1]`–`[43]` already exist in the report and keep their numbers. The replacement adds these seven; paste them after `[43]`:

```text
[44] S. Zhang et al., "Robust failure diagnosis of microservice system through multimodal data,"
     IEEE Trans. Serv. Comput., vol. 16, no. 6, pp. 3851–3864, Nov./Dec. 2023,
     doi: 10.1109/TSC.2023.3290018.

[45] R. Xin, P. Chen, and Z. Zhao, "CausalRCA: Causal inference based precise fine-grained root
     cause localization for microservice applications," J. Syst. Softw., vol. 203, art. 111724,
     Sep. 2023, doi: 10.1016/j.jss.2023.111724.

[46] Z. Zhao et al., "CHASE: A causal hypergraph based framework for root cause analysis in
     multimodal microservice systems," arXiv:2406.19711, Jun. 2024. [Preprint]

[47] L. Zheng, Z. Chen, H. Chen, and J. He, "Online multi-modal root cause analysis,"
     arXiv:2410.10021, Oct. 2024. [Preprint]

[48] C. Zhao et al., "Robust multimodal failure detection for microservice systems,"
     in Proc. ACM SIGKDD (ADS Track), 2023.

[49] L. Pham, H. Ha, and H. Zhang, "Root cause analysis for microservices based on causal
     inference: How far are we?," in Proc. ASE, 2024.

[50] J. Xu et al., "OpenRCA: Can large language models locate the root cause of software
     failures?," in Proc. ICLR, 2025.
```
