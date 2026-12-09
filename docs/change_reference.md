# Change Reference Plan — `ilovepdf_merged.docx`

**Purpose:** page-by-page list of every citation/reference change needed in the latest draft, the order to make them, and the reason each number is assigned.

**Sources of truth**
- Corrected text: `docs/report_v2_proper.md`
- Evidence audit: `docs/reference_and_gap_audit.md`
- Page numbers below are from the report's own **Table of Contents (p. 2)**. They will shift after edits — re-check the TOC at the end.

---

## 0. What is wrong in the latest docx (one paragraph)

The body text already uses the correct citation numbers, but the **reference list was pasted in a different order**. In the docx list: `[3]` and `[5]` are swapped, `[4]` and `[6]` are swapped, one extra CI paper is inserted at `[19]`, one more at `[33]`, and four duplicates are appended at `[46]`–`[50]`. The four tool references (OpenTelemetry, Prometheus, Jaeger, Drain3) that should be `[40]`–`[43]` are **missing**. So a reader who follows any citation from `[3]` onward lands on the wrong paper, even though the sentence is citing the right one.

**Therefore the fix is: replace the list, not the body.** Then repair the few table rows and sentences that use old or shifted numbers.

---

## 1. Page-by-page change list

### p. 2 — Table of Contents

| Change | From | To |
|---|---|---|
| Section 2.3 title | `2.3 Theoretical / Conceptual Foundations` | `2.3 Conceptual Foundations` |
| Section numbering | `2.5 Mapping …`, `2.6 Chapter Summary` | `2.5 Chapter Summary` (Mapping is part of 2.4) |
| Page range | `2.4 … 13-14` | keep, but re-check after edits |

The body already says "Conceptual Foundations" and numbers the summary 2.5, so the TOC is the part that is out of date.

### p. 3 — List of Figures / List of Tables

| Change | Why |
|---|---|
| Figure 1.2 "Six-stage analysis pipeline" is listed but **does not exist in the body** | either add the six-stage figure in 2.3, or delete the row |
| Table caption for the component-mapping table says **Table 2.1** in the body | it is the second table; must be **Table 2.2** |

### p. 4–5 — §1.1 Background

No sentence change is needed **once the list is replaced**. Check only that these resolve:

| Citation | Must point to |
|---|---|
| `[1]` | Usman observability survey |
| `[2]` | MicroRCA |
| `[3]` | LogSage |
| `[4]` | ObservaSage repository |
| `[5]`, `[6]` | Barata survey, Zhang survey (the "single signal may not explain" sentence) |
| `[12]` | RCAEval |

### p. 5 — §1.2 Statement of the Problem

No citation change.

### p. 6 — §1.3 Research Gap  ← **the main change**

Delete all six gaps and paste the three-gap version from `docs/report_v2_proper.md` (§1.3). New citations introduced here:

| Gap | Citations used | What each proves |
|---|---|---|
| Gap 1 | `[14]`, `[15]`, `[3]`, `[19]`, `[2]`, `[38]`, `[11]`, `[47]`, `[44]` | logs-only methods; log detection unsolved; metric-only; trace-only; authors state single-source dominance |
| Gap 2 | `[44]`, `[45]`, `[11]`, `[46]`, `[47]`, `[48]`, `[49]`, `[5]` | multimodal methods exist but are learned/opaque; survey reports explainability limits |
| Gap 3 | `[50]`, `[28]`, `[3]` | LLMs over raw telemetry solve 11.34 %; existing LLM work uses text/logs |
| not a gap | `[12]` | RCAEval already supplies the benchmark |

Remove these unsupported items while you are here: "239 tri-modal and 359 logs-only", the sentence "Its reported results belong to LogSage…", and the "only one in this review" claim.

### p. 7 — §1.4 Research Aim and Objectives

No citation change. (The objectives already match the corrected module-based version.)

### p. 8 — §1.5 Organization of the Report

No citation change.

### p. 9 — §2.1 and §2.2

Add the **search record** to §2.2: databases (IEEE Xplore, ACM DL, SpringerLink, ScienceDirect, arXiv, dblp), search dates, and the query strings. This is the only evidence for "to the best of our review"; no paper can provide it.

### p. 10–12 — §2.3 Conceptual Foundations

| Location | Current text | Change | Why |
|---|---|---|---|
| Log-parsing paragraph | "Le and Zhang show … parsing quality [19], and later propose parsing-free detection [20]" | "Le and Zhang found that parsing errors degrade detection and proposed a parsing-free approach **[20]**; a later evaluation found that training-data selection, grouping and class distribution strongly affect results **[19]**" | the parsing-free paper is 2021; "How far are we?" is 2022 — the history was reversed |
| Same paragraph | range `[17]–[26]` | `[19]–[26], [34]` | `[17]` UniLoc and `[18]` CI review are not log-parsing work |
| Metric paragraph | "logs and traces … [11], [38]" | `[11], [44]` | `[38]` ServiceAnomaly uses traces + profiling metrics, not logs; DiagFusion does use all three |
| Trace paragraph | "incomplete sampling may hide relevant evidence [1]" | "trace collection and storage are expensive at scale [1]" | the sampling claim is not in Usman's abstract |
| Trace paragraph | "traces combined with profiling metrics [38], [39]" | "trace-based detection with profiling metrics [38], [39]" | `[39]` is trace+NLP, not profiling |
| LLM paragraph | "avoid … remediation without … human approval [28], [29]" | delete the clause, end at "include uncertainty where appropriate." | neither abstract states a human-approval requirement |

### p. 13–14 — §2.4 and Table 2.1

Table 2.1 was numbered against the broken docx list. Change the **row labels** only:

| Row label now | Must become | Paper |
|---|---|---|
| `[22]` | `[21]` | Xiao, LLM-assisted parsing |
| `[23]` | `[22]` | LogPrompt |
| `[24]` | `[23]` | LogGPT |
| `[25]` | `[24]` | Shan, configuration errors |
| `[28]` | `[27]` | Sarda, LLM auto-remediation |
| `[29]` | `[28]` | Ahmed, cloud incident mitigation |
| `[40]` | `[38]` | ServiceAnomaly |
| `[43]` | `[12]` | RCAEval |
| `[42]` | `[11]` | MRCA |
| `[44]` | `[5]` | Barata survey |

Also in the MRCA row: "Combines traces and logs" → "Combines multi-modal telemetry" (the abstract covers traces, logs and metrics).

### p. 15 — Table 2.2 (component mapping)

| Change | Why |
|---|---|
| Caption `Table 2.1` → `Table 2.2` | it is the second table |
| Add `[40]` after "OpenTelemetry Astronomy Shop" | tool reference |
| Add `[41]` after "Prometheus queries" | tool reference |
| Add `[42]` after "Jaeger error spans" | tool reference |
| Add `[43]` after "Drain3 templates" | tool reference |

### p. 16 — §2.6 Chapter Summary

No citation change. Keep "to the best of our review" wording if you mention the absence of a comparable pipeline.

### p. 17–18 — References

**Replace the entire list** with the 50 entries in `docs/report_v2_proper.md`. This single action fixes the swap, the +1/+2 shifts, the duplicates and the missing tool references. Then apply the five entry-level corrections:

| Entry | Correction |
|---|---|
| `[2]` | first author is **L. Wu**, not "W. Li" |
| `[3]` | check page start (may be 3741, not 3742) |
| `[4]` | author list is the project team; fix repo name |
| `[20]` | year is **2021**, not 2022 |
| `[38]`, `[39]` | add the missing author lists |

---

## 2. Order of work

1. **Replace the reference list first** (p. 17–18). Until this is done, no number can be trusted.
2. **Fix Table 2.1 and Table 2.2 row labels** (p. 13–15), because they were built against the old list.
3. **Rewrite §1.3** (p. 6) with the three cited gaps.
4. **Apply the six sentence fixes** in §2.3 (p. 10–12) and the wording fixes on p. 14.
5. **Add the search record** to §2.2 (p. 9).
6. **Validate**: every `[n]` in the body must appear exactly once in the list, and the list must run `[1]`–`[50]` with no duplicates.
7. **Optional final pass**: run Zotero/Mendeley and let it renumber in order of first appearance before submission.

### Validation commands

```bash
# list every in-text number
grep -oE '\[[0-9]+\]' <report>.md | sort -u

# list every reference number
grep -oE '^\[[0-9]+\]' <report>.md | sort -u

# find duplicates in the list
grep -oE '^\[[0-9]+\]' <report>.md | sort | uniq -d

# find uncited references
comm -13 <(grep -oE '\[[0-9]+\]' <report>.md | tr -d '[]' | sort -un) \
         <(grep -oE '^\[[0-9]+\]' <report>.md | tr -d '[]' | sort -un)
```

---

## 3. Why each citation has this number

### The numbering rule used

1. **One paper = one number.** The duplicates in the docx (`[46]` MRCA, `[47]` RCAEval, `[48]`/`[49]` Barata, `[50]` Zhang survey) are deleted; each keeps its original number (`[11]`, `[12]`, `[5]`, `[6]`).
2. **Existing numbers are preserved** for the 43 papers the body already cites. Chapter 2 cites `[13]`–`[39]` dozens of times; renumbering them inline would require editing every page and would introduce new errors the night before the review.
3. **New papers are appended at the end** as `[44]`–`[50]`, so nothing already cited shifts. This is deliberate: appending is not strict "first appearance" order, but it is the only change that keeps the whole body stable.
4. **Within the appended block**, the order follows the gap narrative: the multimodal cluster first (`[44]` DiagFusion, `[45]` CausalRCA, `[46]` CHASE, `[47]` OCEAN, `[48]` AnoFusion), then the causal-RCA evaluation (`[49]` Pham), then the LLM benchmark (`[50]` OpenRCA).

### Why specific papers got specific numbers

| No. | Paper | Why this number |
|---|---|---|
| `[1]` | Usman survey | first source cited in §1.1; defines the three pillars |
| `[2]` | MicroRCA | second method cited in §1.1; the resource/metric baseline |
| `[3]` | LogSage | the project's base paper; already `[3]` in §1.1 and §2.3 |
| `[4]` | ObservaSage repository | own implementation; cited once in §1.1 |
| `[5]`, `[6]` | Barata + Zhang surveys | the two survey sources behind "single signal may not explain" |
| `[11]` | MRCA | the closest multi-modal competitor; already `[11]` everywhere |
| `[12]` | RCAEval | the benchmark used by the evaluation; already `[12]` |
| `[14]`, `[15]` | DeepLog, LogAnomaly | the logs-only baselines named in the gap |
| `[19]`, `[20]` | Le & Zhang (ICSE 2022), Le & Zhang (ASE 2021) | both already cited in the log-parsing paragraph |
| `[28]` | Ahmed et al. | the LLM-on-text-summaries example in Gap 3 |
| `[38]`, `[39]` | ServiceAnomaly, tracing+NLP | trace-based detection evidence; already `[38]`/`[39]` |
| `[40]`–`[43]` | OpenTelemetry, Prometheus, Jaeger, Drain3 | tool references used in Table 2.2; they were **missing** from the docx list |
| `[44]` | DiagFusion | first multimodal system named in Gap 1/2 |
| `[45]` | CausalRCA | fine-grained causal method; Gap 2 |
| `[46]` | CHASE | learned hypergraph multimodal method; Gap 2 |
| `[47]` | OCEAN | online multi-modal method that states the single-modality limitation; Gap 1/2 |
| `[48]` | AnoFusion | multimodal detection showing single-modal misses; Gap 2 |
| `[49]` | Pham, Ha & Zhang (ASE 2024) | causal-RCA evaluation: effectiveness depends on dataset/fault |
| `[50]` | OpenRCA | the quantitative LLM limit (11.34 % of 335); Gap 3 |

### Why the table rows were wrong

Table 2.1 was numbered from an **older list generation**, so its labels are shifted by +1 or +2 compared with the body:

- `[22]`–`[25]` → `[21]`–`[24]`: the docx list inserted Mohammed at `[19]`, so every later entry is +1.
- `[28]`, `[29]` → `[27]`, `[28]`: same +1 shift.
- `[40]`, `[42]`, `[43]`, `[44]` → `[38]`, `[11]`, `[12]`, `[5]`: these rows came from the duplicate tail of the docx list (`[40]` ServiceAnomaly was +2 after the second insertion; `[42]` MRCA and `[43]` RCAEval were the appended duplicates; `[44]` was the duplicated survey).

Once the list is replaced and the rows are corrected, every number in the document points to exactly one paper.

### One caveat to state honestly

This numbering keeps the report stable but is not strict IEEE "order of first appearance". If your guide checks that rule, run one final Zotero/Mendeley renumber at the end: it will renumber automatically and update every in-text citation. Do that **after** the content edits, never before, or you will chase numbers across the whole report.
