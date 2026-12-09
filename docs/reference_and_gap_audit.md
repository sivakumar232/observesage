# Reference and Gap Audit — ObservaSage 4-2 Report

**Scope:** `4-2_ObservaSage_Review_Report_Corrected.md` (clean source) and `4-2 project modify3.docx` (submitted draft).
**Status tags:** `[S]` = the authors themselves state the limitation · `[Sc]` = true by the paper's scope (what data/task it covers) · `[!]` = not confirmed, do not cite as-is.
**Verification:** OpenRCA, DiagFusion, CausalRCA and CHASE were checked against publisher/arXiv pages while writing this file. Other entries are marked `[!]` until one abstract/conclusion is opened.

---

## 0. Bottom line

1. **The `.md` report is clean; the `.docx` reference list is corrupted.** The `.md` has 43 references, no duplicates, and correct numbering. The `.docx` has 45 entries: 2 extra papers inserted at positions 19 and 33, 4 duplicates appended at 42–45, and the 4 tool references `[40]`–`[43]` (OpenTelemetry, Prometheus, Jaeger, Drain3) are **missing entirely**.
2. Most of the "wrong citation numbers" are caused by the corrupted `.docx` list, **not** by the body text. The body already uses the `.md` numbering.
3. The real content problems are about **6 sentences/claims**, listed in §4 and §5.
4. The gap section can be rebuilt with **3 defensible gaps**, all cited, in §1.

---

## 1. Corrected Research Gap section (paste-ready)

> Prior work has advanced log anomaly detection, metric-based diagnosis, trace localisation and LLM-assisted incident analysis. The limitations below are taken from what the reviewed papers report; this project's own results appear in Chapter 2 as corroboration, not as proof of a field-wide gap.
>
> **Gap 1 — Single-signal evidence remains dominant.** DeepLog [14], LogAnomaly [15] and LogSage [3] analyse logs only, and a large evaluation of log-based detectors concludes that the problem is not yet solved [19]. MicroRCA localises performance and resource problems from metrics but does not use log evidence [2], while trace-based detection with profiling metrics [38] targets anomaly detection rather than root-cause ranking. The authors of MRCA state that most existing RCA relies on single-source data [11], OCEAN makes the same observation for online RCA [47], and DiagFusion reports that most failure-diagnosis methods use only one modality [44]. This motivates testing whether fusing all three signals improves localisation.
>
> **Gap 2 — Multimodal methods exist, but they are learned and opaque.** Multimodal RCA is not absent: DiagFusion [44], CausalRCA [45], MRCA [11], CHASE [46] and OCEAN [47] already combine signals, and AnoFusion shows that single-modal detectors miss failures because they ignore cross-modal correlation [48]. These methods are, however, learned GNN, causal-graph or hypergraph models — DiagFusion trains on historical failures [44] — and the survey of 117 studies identifies explainability, scalability and real-time applicability as unresolved [5]. This motivates a deterministic, case-inspectable fusion baseline. The claim is that such a baseline is auditable and reproducible, not that it is more accurate than these methods; a direct comparison remains future work.
>
> **Gap 3 — What evidence to give an LLM.** LLM diagnosis is bounded by the evidence it receives. OpenRCA reports that the best model, with a specialised agent over 68 GB of three-signal telemetry, solved only 11.34 % of 335 failures [50]. Ahmed et al. supply incident title and summary text rather than telemetry [28], and LogSage applies an LLM to CI/CD logs only [3]. These results motivate a small, bounded cross-signal evidence prompt. Whether such a prompt improves live LLM diagnosis is not established here and is reported as future work.
>
> Evaluation data is **not** treated as a gap: RCAEval already provides 735 failure cases across three systems, eleven fault types and fifteen baselines [12]. The claim that no reviewed study combines all three signals with a token-bounded anonymised prompt and a deterministic no-LLM control is based on the search record in Section 2.2 and is stated as "to the best of our review".

**Don't write:** "to the best of our review, no study does X" without the search record in §2.2. That sentence comes from your search, not from a paper.

---

## 2. Gap → evidence map

| Gap | Safe claim | Cite (tags) | Do NOT use |
|---|---|---|---|
| **G1** Single-signal dominance | Single-signal methods remain common; authors state it | MRCA [11] `[S]`; OCEAN [47] `[S]`; DiagFusion [44] `[S]`; Le & Zhang [19] `[S]`; LogSage [3] `[Sc]`; MicroRCA [2] `[Sc]`; ServiceAnomaly [38] `[Sc]` | Your 10.00 % / 60.00 % ablation numbers as proof; Usman [1] for "trace sampling hides evidence" (not confirmed) |
| **G2** Multimodal learning is opaque | Existing multimodal methods are learned and history-dependent; surveys report explainability limits | DiagFusion [44] `[S]` (trains on historical failures); CausalRCA [45] `[S]` (all-metric localisation still hard); CHASE [46] `[Sc]` (learned hypergraph); Barata [5] `[S]` (explainability/scalability); Zhang survey [6] `[Sc]` | "No study does X" as fact; "only one in this review" superlative |
| **G3** LLM evidence problem | LLMs over raw telemetry solve few cases; existing LLM work uses text/logs | OpenRCA [50] `[S]` (11.34 %); Ahmed [28] `[Sc]` (title+summary); LogSage [3] `[Sc]` (CI/CD logs) | `[7]`–`[10]` as a blanket "hallucination" citation (not confirmed); Ahmed for "human approval" (not in abstract) |
| **Evaluation data** | Not a gap | RCAEval [12] `[Sc]` (735 cases, 3 systems, 11 faults, 15 baselines) | "239 tri-modal and 359 logs-only" (no citation; does not match RCAEval's published counts) |

---

## 3. Reference-file audit: `.md` vs `.docx`

### 3.1 The exact `.docx` mapping

| `.docx` entry | What it is | Correct `.md` number | Action |
|---|---|---|---|
| 1–2 | Usman, MicroRCA | 1–2 | keep |
| 3 | Barata survey | **5** | move back to 5 |
| 4 | Zhang survey | **6** | move back to 6 |
| 5 | LogSage | **3** | move back to 3 |
| 6 | own GitHub repo | **4** | move back to 4 (and fix entry) |
| 7–18 | Roy … Arani | 7–18 | keep |
| 19 | **Mohammed (extra)** | — | delete or add with a purpose |
| 20–32 | Le & Zhang … Chaudhary | 19–31 | shift −1 |
| 33 | **Sharma (extra)** | — | delete or add with a purpose |
| 34–41 | LogChunks … tracing-NLP | 32–39 | shift −2 |
| 42 | MRCA duplicate | 11 | delete |
| 43 | RCAEval duplicate | 12 | delete |
| 44 | Barata duplicate | 5 | delete |
| 45 | Zhang-survey duplicate | 6 | delete |
| — | OpenTelemetry, Prometheus, Jaeger, Drain3 | **40–43** | **re-add; currently missing** |

### 3.2 Entry-level flaws in the `.md` list (the one to keep)

| No. | Reference | Flaw | Fix |
|---|---|---|---|
| [2] | MicroRCA | first author is **L. Wu**, not "W. Li" | `L. Wu, J. Tordsson, E. Elmroth, and O. Kao` |
| [4] | own GitHub repo | "S. Kumar" matches no author on the title page; repo spelled "observesage"; a repo is not literature | use the team's names, fix the repo name, and cite only as implementation |
| [3] | LogSage | page range 3742–3753; PDF may start at 3741 | check the first page before submission |
| [6] | Zhang survey | `.docx` Table 2.1 dates it 2025, list says 2026 | confirm TOSEM vol. 35, no. 1, art. 2, 2026 |
| [20] | Le & Zhang, "without log parsing" | dated **2022**, DOI prefix and dblp say **ASE 2021**, pp. 492–504 | change year to **2021** |
| [26] | Ju, ISSREW 2024 | author list only "H. Ju" | check whether it is "Ju et al." |
| [38] | ServiceAnomaly | **no authors** | add `M. Panahandeh, A. Hamou-Lhadj, M. Hamdaqa, and J. Miller` |
| [39] | Tracing + NLP | **no authors** | add `Kohyarnejadfard, Aloise, Azhari, and Dagenais` |
| [35]–[37] | AIOps survey, Hadadi, LogLLM | arXiv-only | label as preprints or check for published versions |
| [18], [31] | Arani (CI review), Chaudhary (CI chatbot) | no clear role in a microservice-RCA review | give each a purpose in the text, or remove |
| [13], [15]–[17], [21]–[25], [27], [29], [30], [33], [34] | log/RCA methods | not checked line-by-line in this audit | open each abstract once; keep only if it supports a sentence |

**Summary of real defects:** 1 wrong author, 1 wrong year, 2 missing author lists, 1 wrong repo/authorship, 1 page range to check, 3 preprints to label, 2 CI papers to justify. Everything else is `[!]` verification work, not a known error.

### 3.3 `.docx`-only problems

| Problem | Count | Action |
|---|---|---|
| Duplicates (MRCA, RCAEval, Barata, Zhang survey) | 4 | delete |
| Extra inserted papers (Mohammed, Sharma) | 2 | delete or justify |
| Missing tool references (OpenTelemetry, Prometheus, Jaeger, Drain3) | 4 | restore as `[40]`–`[43]` |

---

## 4. Genuine text fixes (independent of the list)

| Location | Current sentence | Problem | Fix |
|---|---|---|---|
| §2.3 | "Le and Zhang show … sensitive to parsing quality [19], and later propose parsing-free detection [20]" | history is backwards: parsing-free is 2021, "How far are we?" is 2022 | "Le and Zhang found that parsing errors degrade detection and proposed a parsing-free approach [20]; a later evaluation found that training-data selection, grouping and class distribution strongly affect results [19]." |
| §2.3 | "parser-independent detection, semi-supervised, transformer-based, LLM-assisted parsing [17]–[26]" | range includes UniLoc (CI localisation) and Arani (CI review) | restrict to the log papers, e.g. `[19]–[26]`, plus PLELog [34] for semi-supervised |
| §2.3 | "metrics together with logs and traces … [11], [38]" | [38] ServiceAnomaly uses traces + profiling metrics, not logs | cite `[11], [44]` (MRCA, DiagFusion) |
| §2.3 | "MRCA combines traces and logs [11]" | MRCA abstract says multi-modal, e.g. traces, logs and metrics | "MRCA combines multi-modal telemetry [11]" |
| §2.3 | "traces combined with profiling metrics [38], [39]" | both are trace-based, only ServiceAnomaly uses profiling metrics | "trace-based detection with profiling metrics [38], [39]" |
| §1.1 | "Its reported results belong to LogSage and must not be attributed to ObservaSage." | reads like a drafting instruction | delete, or move to a methods note |
| §1.3 / Table 2.1 | "239 tri-modal and 359 logs-only cases" | no citation; does not match RCAEval's published counts | replace with "735 failure cases, three systems, eleven fault types and fifteen baselines [12]" |
| after Table 2.1 | "the only one in this review that combines all three signals …" | superlative not supported by the reviewed set | "in this review, the combination of three signals with a token-bounded prompt and a no-LLM control is not reported by the compared studies" |

---

## 5. Claims whose reference could not be confirmed

| Claim | Currently cited | Verdict | Action |
|---|---|---|---|
| LLM RCA has "reliability and hallucination concerns" | [7]–[10] | not confirmed as a set | cite a paper that states it, or use OpenRCA [50] ("models handle only the simplest cases") |
| Remediation needs human approval | [28], [29] | not found in Ahmed's abstract | remove the claim or verify full text |
| Trace sampling hides evidence | [1] | not confirmed from Usman's abstract | remove, or verify the full text |
| "239 tri-modal, 359 logs-only" | none | wrong/unsourced | replace with RCAEval's published counts [12] |
| "MRCA combines traces and logs" | [11] | abstract says multi-modal | reword |
| "the only one in this review …" | none | unsupported | soften |
| Your own ablation percentages as gap proof | self | circular | move to Chapter 2 results; use only as "consistent with" |

---

## 6. New references to add (verified in this audit)

Add these after `[43]`. Numbers `[44]`–`[50]` are stable if you append; if you renumber with Zotero, numbers will change.

```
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

`[44]`, `[45]`, `[46]`, `[50]` were checked against the publisher/arXiv page. `[47]`, `[48]`, `[49]` come from the earlier audit and need one confirm.

**Do not add** unless you give each a purpose: Mohammed (AI-driven CI/CD), Sharma (AI in CI/CD), Arani (CI review), Chaudhary (CI chatbot). None is microservice-RCA evidence.

---

## 7. Search record for Section 2.2 (required for "no reviewed study")

Fill this in and keep it. It is the only evidence behind a "no study does X" sentence.

| Field | What to record |
|---|---|
| Databases | IEEE Xplore, ACM DL, SpringerLink, ScienceDirect, arXiv, dblp |
| Search dates | start and end date of each search |
| Query strings | e.g. `"root cause analysis" AND ("multimodal" OR "multi-modal") AND microservice`; `"log" AND "metric" AND "trace" AND "RCA"` |
| Inclusion | 2022–2026, plus foundational 2017–2021; telemetry-based RCA |
| Exclusion | no telemetry, no RCA, non-peer-reviewed blog posts |
| Screening | titles → abstracts → full text; record counts at each stage |
| Result | number kept, and the exact sentence: "to the best of our review, …" |

---

## 8. Fix order

1. Replace the `.docx` reference list with the `.md` list (43 entries), then append `[44]`–`[50]`.
2. Apply §3.2 corrections: [2] author, [20] year, [38]/[39] authors, [4] authorship/name, [3] page start.
3. Replace §1.3 with §1 above.
4. Apply the 7 text fixes in §4 and delete the 3 unsupported claims in §5.
5. Add the search record to §2.2.
6. Open every `[!]` abstract once; keep the paper only if one sentence cites it.
7. Final check: every `[n]` in the text resolves to the same paper in the list; no duplicate; numbering in order of first citation.
