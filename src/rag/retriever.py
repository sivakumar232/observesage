"""
Multi-Modal Telemetry-RAG Retriever for ObservaSage.
Retrieves and indexes localized anomaly context across Logs, Metrics, and Traces:
- Log Retriever: Drain3 novel template diffing + keyword search + asymmetric context expansion (m=3, n=7)
- Metric Retriever: Baseline rolling Z-score deviations (|z| >= 3.0), slope dM/dt, and latency divergence
- Trace Retriever: Jaeger DAG DFS critical path traversal and bottleneck/error leaf extraction

Synthesizes retrieved signals into a bounded multimodal RAG prompt strictly under 2,500 BPE tokens.
"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from src.fusion import FusionEngine
from src.llm.langfuse_tracer import observe_if_configured, record_span_details
from src.llm.prompt import build_multimodal_prompt_with_breakdown, count_bpe_tokens
from src.log_processor import LogSageProcessor
from src.metrics_processor import MetricsProcessor
from src.schemas.evidence import LogEvidence, MetricEvidence, TraceEvidence
from src.schemas.rca_report import EvidenceTriangulation, FailureCategory
from src.schemas.telemetry import TelemetrySnapshot
from src.trace_processor import TraceProcessor


@dataclass
class RetrievedRAGContext:
    """Retrieved multi-signal context ready for LLM diagnostic generation."""
    run_id: str
    scenario: str
    rag_prompt: str
    token_count: int
    candidate_services: list[str]
    hypothesized_category: FailureCategory
    triangulation: EvidenceTriangulation
    log_evidences: dict[str, LogEvidence]
    metric_evidence: MetricEvidence | None
    trace_evidence: TraceEvidence | None
    confidence: float = 0.70
    fusion_debug: dict[str, Any] = field(default_factory=dict)
    prompt_section_tokens: dict[str, int] = field(default_factory=dict)


class TelemetryRAGRetriever:
    """
    Retriever that extracts and ranks anomalies from raw telemetry,
    producing an augmented prompt context for generative LLM diagnosis.
    """

    def __init__(
        self,
        max_prompt_tokens: int | None = None,
        z_threshold: float | None = None,
        oom_slope_threshold_bytes_per_sec: float | None = None,
        config_path: Path | str | None = None,
    ):
        from src.fusion.engine import load_fusion_config
        cfg = load_fusion_config(config_path)
        prompt_cfg = cfg.get("prompt", {})
        self.max_prompt_tokens = max_prompt_tokens if max_prompt_tokens is not None else int(prompt_cfg.get("max_total_tokens", 2400))
        # Note: LogSageProcessor is instantiated per retrieve() call to prevent Drain3 state bleed.
        self.metrics_processor = MetricsProcessor(
            z_threshold=z_threshold,
            oom_slope_threshold_bytes_per_sec=oom_slope_threshold_bytes_per_sec,
            config_path=config_path,
        )
        self.trace_processor = TraceProcessor()
        self.fusion_engine = FusionEngine(config_path=config_path)
        self._cached_run_id: str | None = None
        self._cached_log_evidences: dict[str, LogEvidence] | None = None
        self._cached_metric_evidence: MetricEvidence | None = None
        self._cached_trace_evidence: TraceEvidence | None = None

    @observe_if_configured(name="logsage-log-processing")
    def _process_logs(self, snapshot: TelemetrySnapshot) -> dict[str, LogEvidence]:
        if self._cached_run_id == snapshot.run_id and self._cached_log_evidences is not None:
            return self._cached_log_evidences

        log_processor = LogSageProcessor()
        if snapshot.baseline and snapshot.baseline.logs:
            log_processor.miner.train_baseline_from_runs([snapshot.baseline.logs])
            log_processor.is_baseline_ready = True
        else:
            log_processor.load_or_train_baselines()

        log_evidences = log_processor.process_all_logs(snapshot.logs)
        snippets_count = sum(len(ev.snippets) for ev in log_evidences.values())
        novel_count = sum(ev.novel_templates_count for ev in log_evidences.values())
        record_span_details(
            name="logsage-log-processing",
            input_data={"total_services": len(snapshot.logs)},
            output_data={
                "services_with_evidence": len(log_evidences),
                "total_snippets": snippets_count,
                "novel_templates": novel_count,
            },
        )
        self._cached_run_id = snapshot.run_id
        self._cached_log_evidences = log_evidences
        return log_evidences

    @observe_if_configured(name="metrics-anomaly-detection")
    def _process_metrics(
        self, snapshot: TelemetrySnapshot, mode: str
    ) -> MetricEvidence | None:
        if mode not in ["logs-metrics", "fusion"]:
            return None
        if self._cached_run_id == snapshot.run_id and self._cached_metric_evidence is not None:
            return self._cached_metric_evidence

        ev = self.metrics_processor.process(
            incident_metrics=snapshot.metrics,
            baseline_metrics=snapshot.baseline_metrics,
        )
        record_span_details(
            name="metrics-anomaly-detection",
            input_data={"series_count": len(snapshot.metrics)},
            output_data={
                "total_alerts": len(ev.alerts),
                "has_oom_alert": ev.has_oom_alert,
                "has_latency_anomaly": ev.has_latency_anomaly,
            },
        )
        self._cached_metric_evidence = ev
        return ev

    @observe_if_configured(name="trace-causal-analysis")
    def _process_traces(
        self, snapshot: TelemetrySnapshot, mode: str
    ) -> TraceEvidence | None:
        if mode not in ["logs-traces", "fusion"]:
            return None
        if self._cached_run_id == snapshot.run_id and self._cached_trace_evidence is not None:
            return self._cached_trace_evidence

        ev = self.trace_processor.process(
            incident_traces=snapshot.traces,
            baseline_traces=snapshot.baseline_traces,
        )
        record_span_details(
            name="trace-causal-analysis",
            input_data={"traces_count": len(snapshot.traces)},
            output_data={
                "error_spans": ev.error_spans_count,
                "bottlenecks": ev.latency_bottlenecks_count,
                "culprit_service": ev.culprit_service,
            },
        )
        self._cached_trace_evidence = ev
        return ev

    @observe_if_configured(name="cross-modal-fusion")
    def _correlate_fusion(
        self,
        log_evidences: dict[str, LogEvidence],
        metric_evidence: MetricEvidence | None,
        trace_evidence: TraceEvidence | None,
    ):
        ranked_candidates, failure_cat, triangulation, initial_conf, fusion_debug = (
            self.fusion_engine.correlate_with_debug(
                log_evidences=log_evidences,
                metric_evidence=metric_evidence,
                trace_evidence=trace_evidence,
            )
        )
        record_span_details(
            name="cross-modal-fusion",
            input_data={
                "log_services": list(log_evidences.keys()),
                "has_metric_evidence": metric_evidence is not None,
                "has_trace_evidence": trace_evidence is not None,
            },
            output_data={
                "ranked_candidates": ranked_candidates[:5],
                "hypothesized_category": failure_cat.value,
                "confidence": initial_conf,
            },
        )
        return ranked_candidates, failure_cat, triangulation, initial_conf, fusion_debug

    @observe_if_configured(name="rag-prompt-assembly")
    def _assemble_prompt(
        self,
        snapshot: TelemetrySnapshot,
        log_evidences: dict[str, LogEvidence],
        metric_evidence: MetricEvidence | None,
        trace_evidence: TraceEvidence | None,
        mode: str,
    ):
        rag_prompt, section_tokens = build_multimodal_prompt_with_breakdown(
            run_id=snapshot.run_id,
            log_evidences=log_evidences,
            metric_evidence=metric_evidence,
            trace_evidence=trace_evidence,
            mode=mode,
            max_total_tokens=self.max_prompt_tokens,
        )
        record_span_details(
            name="rag-prompt-assembly",
            input_data={"mode": mode, "max_tokens": self.max_prompt_tokens},
            output_data={
                "section_tokens": section_tokens,
                "prompt_characters": len(rag_prompt),
            },
        )
        return rag_prompt, section_tokens

    def retrieve(
        self,
        snapshot: TelemetrySnapshot,
        mode: Literal["logs-only", "logs-metrics", "logs-traces", "fusion"] = "fusion",
    ) -> RetrievedRAGContext:
        """
        Executes multi-modal retrieval across all telemetry signals in the snapshot.
        """
        if self._cached_run_id != snapshot.run_id:
            self._cached_run_id = snapshot.run_id
            self._cached_log_evidences = None
            self._cached_metric_evidence = None
            self._cached_trace_evidence = None

        # 1. Log Retrieval (LogSage Drain3 + Asymmetric Context Expansion)
        log_evidences = self._process_logs(snapshot)

        # 2. Metric Retrieval (Z-score spike detection & memory slope)
        metric_evidence = self._process_metrics(snapshot, mode)

        # 3. Trace Retrieval (Jaeger DAG & DFS leaf culprit)
        trace_evidence = self._process_traces(snapshot, mode)

        # 4. Multi-Signal Evidence Triangulation & Candidate Scoring
        ranked_candidates, failure_cat, triangulation, initial_conf, fusion_debug = (
            self._correlate_fusion(
                log_evidences=log_evidences,
                metric_evidence=metric_evidence,
                trace_evidence=trace_evidence,
            )
        )

        # 5. RAG Prompt Assembly with Strict Token Budget Guarantee
        rag_prompt, section_tokens = self._assemble_prompt(
            snapshot=snapshot,
            log_evidences=log_evidences,
            metric_evidence=metric_evidence,
            trace_evidence=trace_evidence,
            mode=mode,
        )

        token_count = section_tokens.get("total") or count_bpe_tokens(rag_prompt)
        scenario = snapshot.metadata.scenario if snapshot.metadata else "unknown"

        return RetrievedRAGContext(
            run_id=snapshot.run_id,
            scenario=scenario,
            rag_prompt=rag_prompt,
            token_count=token_count,
            candidate_services=ranked_candidates,
            hypothesized_category=failure_cat,
            triangulation=triangulation,
            log_evidences=log_evidences,
            metric_evidence=metric_evidence,
            trace_evidence=trace_evidence,
            confidence=initial_conf,
            fusion_debug=fusion_debug,
            prompt_section_tokens=section_tokens,
        )
