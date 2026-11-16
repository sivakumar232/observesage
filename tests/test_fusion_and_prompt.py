"""
Unit tests for Checkpoint 3: Multi-Signal Fusion & Dynamic Token Gate.
Verifies:
1. Exact BPE token counting with tiktoken.
2. Strict < 2,500 token ceiling guarantee under heavy telemetry payloads.
3. 4-way ablation prompt modes (logs-only, logs-metrics, logs-traces, fusion).
4. Zero scenario name leakage into the diagnostic prompt.
5. Cross-modal consensus scoring and culprit prioritization in FusionEngine.
"""

from pathlib import Path

from src.fusion import FusionEngine
from src.llm.prompt import (
    build_multimodal_prompt,
    count_bpe_tokens,
    truncate_to_tokens,
)
from src.schemas.evidence import (
    LogEvidence,
    LogSnippet,
    MetricAlert,
    MetricEvidence,
    TraceEvidence,
    TraceSpanEvidence,
)
from src.schemas.rca_report import FailureCategory


def test_bpe_token_counting_and_truncation():
    sample_text = "Service 'cartservice' threw System.InvalidOperationException: Connection timed out after 3000ms."
    token_count = count_bpe_tokens(sample_text)
    assert token_count > 5
    assert token_count < 30

    long_text = "error line with identifier " * 500
    truncated = truncate_to_tokens(long_text, max_tokens=100)
    assert count_bpe_tokens(truncated) <= 100
    assert "[truncated" in truncated


def test_multimodal_prompt_token_budget_guarantee():
    # Construct large payloads
    huge_log = "2023-03-28T12:00:00Z [ERROR] Failed to query productcatalog items with exception details\n" * 400
    log_ev = {
        "frontend": LogEvidence(
            service="frontend",
            total_raw_lines=500,
            novel_templates_count=10,
            snippets=[LogSnippet(service="frontend", line_number=1, target_line="error", context_after=[])],
            formatted_prompt=huge_log,
        )
    }

    metric_ev = MetricEvidence(
        total_metrics_evaluated=50,
        alerts=[
            MetricAlert(
                metric_name="container_memory_bytes",
                service="cartservice",
                current_value=200000000.0,
                baseline_mean=50000000.0,
                baseline_std=5000000.0,
                z_score=30.0,
                is_oom_risk=True,
                severity="CRITICAL",
                description="Memory spike",
            )
        ],
        formatted_prompt="### Metric Anomaly Alerts:\n- [CRITICAL] cartservice memory spike",
    )

    trace_ev = TraceEvidence(
        total_traces=10,
        total_spans=50,
        error_spans_count=3,
        culprit_service="paymentservice",
        formatted_prompt="### Distributed Trace Analysis:\n- Leaf Culprit: paymentservice",
    )

    prompt = build_multimodal_prompt(
        run_id="run_stress_test_001",
        log_evidences=log_ev,
        metric_evidence=metric_ev,
        trace_evidence=trace_ev,
        mode="fusion",
        max_total_tokens=2400,
    )

    # STRICT BUDGET ASSERTION
    actual_tokens = count_bpe_tokens(prompt)
    assert actual_tokens <= 2400
    # ZERO SCENARIO LEAKAGE ASSERTION
    assert "scenario" not in prompt.lower()
    assert "cartservice_mem" not in prompt


def test_ablation_prompt_modes():
    log_ev = {"frontend": LogEvidence(service="frontend", formatted_prompt="LOG_FRONTEND_DATA")}
    metric_ev = MetricEvidence(formatted_prompt="METRIC_DATA")
    trace_ev = TraceEvidence(formatted_prompt="TRACE_DATA")

    # Mode 1: logs-only
    p_logs = build_multimodal_prompt("id1", log_ev, metric_ev, trace_ev, mode="logs-only")
    assert "LOG_FRONTEND_DATA" in p_logs
    assert "METRIC_DATA" not in p_logs
    assert "TRACE_DATA" not in p_logs

    # Mode 2: logs-metrics
    p_lm = build_multimodal_prompt("id1", log_ev, metric_ev, trace_ev, mode="logs-metrics")
    assert "LOG_FRONTEND_DATA" in p_lm
    assert "METRIC_DATA" in p_lm
    assert "TRACE_DATA" not in p_lm

    # Mode 3: logs-traces
    p_lt = build_multimodal_prompt("id1", log_ev, metric_ev, trace_ev, mode="logs-traces")
    assert "LOG_FRONTEND_DATA" in p_lt
    assert "METRIC_DATA" not in p_lt
    assert "TRACE_DATA" in p_lt

    # Mode 4: fusion
    p_fus = build_multimodal_prompt("id1", log_ev, metric_ev, trace_ev, mode="fusion")
    assert "LOG_FRONTEND_DATA" in p_fus
    assert "METRIC_DATA" in p_fus
    assert "TRACE_DATA" in p_fus


def test_fusion_engine_leaf_culprit_priority():
    engine = FusionEngine()

    # Superficial error in frontend logs (HTTP 500 caller symptom)
    log_ev = {
        "frontend": LogEvidence(
            service="frontend",
            total_raw_lines=100,
            snippets=[LogSnippet(service="frontend", line_number=10, target_line="500 Internal Server Error")],
        )
    }

    # Trace identifies paymentservice as leaf culprit
    trace_ev = TraceEvidence(
        total_traces=1,
        total_spans=3,
        error_spans_count=2,
        root_service="frontend",
        culprit_service="paymentservice",
        culprit_span=TraceSpanEvidence(
            trace_id="t1",
            span_id="s_pay",
            service_name="paymentservice",
            operation_name="/Charge",
            duration_ms=3000.0,
            status_code=14,
            is_leaf_culprit=True,
            depth=2,
        ),
    )

    ranked, failure_cat, triangulation, confidence = engine.correlate(
        log_evidences=log_ev,
        metric_evidence=None,
        trace_evidence=trace_ev,
    )

    # CRITICAL: Trace leaf 'paymentservice' prioritized over superficial 'frontend' log
    assert ranked[0] == "paymentservice"
    assert failure_cat == FailureCategory.EC_3_CASCADE
    assert triangulation.primary_signal in ["TRACES", "FUSION"]
    assert "paymentservice" in triangulation.triangulation_reasoning
    assert confidence >= 0.70


def test_topological_causal_graph_propagation():
    """
    Verifies that when caller (frontend) and callee (cartservice) both log errors,
    the topological dependency graph dampens the caller and attributes causality to callee.
    """
    engine = FusionEngine()

    # Both log errors
    log_ev = {
        "frontend": LogEvidence(
            service="frontend",
            total_raw_lines=50,
            snippets=[LogSnippet(service="frontend", line_number=5, target_line="Failed to connect to cartservice")],
        ),
        "cartservice": LogEvidence(
            service="cartservice",
            total_raw_lines=50,
            snippets=[LogSnippet(service="cartservice", line_number=12, target_line="Out of memory crash")],
        ),
    }

    # Dependency graph shows frontend -> cartservice
    trace_ev = TraceEvidence(
        total_traces=1,
        total_spans=2,
        error_spans_count=1,
        culprit_service="cartservice",
        service_dependency_graph={"frontend": ["cartservice"]},
    )

    ranked, _, _, _ = engine.correlate(log_evidences=log_ev, trace_evidence=trace_ev)
    assert ranked[0] == "cartservice"


def test_dynamic_bayesian_confidence_and_hypothesis_scoring():
    """
    Verifies that multi-signal consensus produces mathematically continuous
    Bayesian confidence (not static constants), and evaluates competing hypotheses dynamically.
    """
    engine = FusionEngine()

    # Weak single-signal evidence
    log_ev_weak = {
        "currencyservice": LogEvidence(
            service="currencyservice",
            snippets=[LogSnippet(service="currencyservice", line_number=1, target_line="error reading rate")],
        )
    }
    _, _cat_weak, _, conf_weak = engine.correlate(log_evidences=log_ev_weak)
    assert 0.50 <= conf_weak <= 0.75

    # Strong tri-modal corroboration
    from src.schemas.evidence import MetricAlert
    metric_ev_strong = MetricEvidence(
        alerts=[
            MetricAlert(
                metric_name="currencyservice/mem",
                service="currencyservice",
                current_value=150.0,
                baseline_mean=50.0,
                baseline_std=5.0,
                z_score=20.0,
                is_oom_risk=True,
                time_to_oom_seconds=45.0,
                description="OOM crash",
            )
        ],
        has_oom_alert=True,
    )
    trace_ev_strong = TraceEvidence(
        total_traces=1,
        total_spans=3,
        error_spans_count=2,
        culprit_service="currencyservice",
        culprit_span=TraceSpanEvidence(
            trace_id="t1",
            span_id="s1",
            service_name="currencyservice",
            operation_name="/convert",
            duration_ms=1000.0,
            depth=2,
            is_leaf_culprit=True,
        ),
    )

    ranked, cat_strong, _, conf_strong = engine.correlate(
        log_evidences=log_ev_weak,
        metric_evidence=metric_ev_strong,
        trace_evidence=trace_ev_strong,
    )

    # Multi-signal Bayesian agreement should dynamically yield high confidence (> 0.90)
    assert conf_strong >= 0.90
    assert cat_strong == FailureCategory.EC_1_OOM
    assert ranked[0] == "currencyservice"


def test_ec4_silent_corruption_and_combined_token_ceiling():
    """
    Verifies:
    1. EC_4_SILENT is reachable when telemetry is silent or logs report data corruption.
    2. SYSTEM_PROMPT + user prompt combined strictly stays under 2,500 BPE tokens.
    """
    from src.llm.prompt import SYSTEM_PROMPT

    engine = FusionEngine()

    # Case A: Silent failure (no error logs, no metric alerts, no trace errors)
    _, cat_silent, _, _ = engine.correlate(log_evidences={})
    assert cat_silent == FailureCategory.EC_4_SILENT

    # Case B: Combined SYSTEM_PROMPT + max-budget user prompt < 2,500 BPE tokens
    huge_log = "2024-01-01T00:00:00Z [ERROR] Unexpected payload mismatch in cart total\n" * 400
    log_ev = {
        "cartservice": LogEvidence(
            service="cartservice",
            total_raw_lines=400,
            novel_templates_count=3,
            snippets=[LogSnippet(service="cartservice", line_number=1, target_line="payload mismatch", context_after=[])],
            formatted_prompt=huge_log,
        )
    }
    user_prompt = build_multimodal_prompt(
        run_id="run_budget_combined_001",
        log_evidences=log_ev,
        mode="fusion",
        max_total_tokens=2400,
    )
    combined_tokens = count_bpe_tokens(SYSTEM_PROMPT) + count_bpe_tokens(user_prompt)
    assert combined_tokens < 2500


def test_fusion_and_metrics_config_loading(tmp_path: Path):
    """
    Verifies:
    1. Default configuration loads from config/fusion.yaml.
    2. Custom yaml paths override specific parameters while retaining defaults.
    3. Explicit initialization arguments override config yaml settings.
    """
    from src.fusion.engine import FusionEngine
    from src.metrics_processor import MetricsProcessor

    # 1. Default config from repo
    engine = FusionEngine()
    assert engine.trace_leaf_weight == 5.0
    assert engine.two_modalities_multiplier == 1.35
    assert engine.urgent_oom_window_sec == 180.0

    metrics = MetricsProcessor()
    assert metrics.z_threshold == 3.0
    assert metrics.oom_slope_threshold_bytes_per_sec == 50000.0

    # 2. Custom config yaml
    custom_yaml = tmp_path / "custom_fusion.yaml"
    custom_yaml.write_text("""
fusion:
  weights:
    trace_leaf: 9.0
  consensus:
    two_modalities_multiplier: 2.0
metrics:
  thresholds:
    z_threshold: 4.5
""")
    custom_engine = FusionEngine(config_path=custom_yaml)
    assert custom_engine.trace_leaf_weight == 9.0
    assert custom_engine.two_modalities_multiplier == 2.0
    # Unspecified in custom yaml falls back to defaults
    assert custom_engine.metric_oom_weight == 6.0

    custom_metrics = MetricsProcessor(config_path=custom_yaml)
    assert custom_metrics.z_threshold == 4.5
    assert custom_metrics.oom_slope_threshold_bytes_per_sec == 50000.0

    # 3. Explicit kwargs override config yaml
    override_engine = FusionEngine(trace_leaf_weight=12.0, config_path=custom_yaml)
    assert override_engine.trace_leaf_weight == 12.0

    # 4. TelemetryRAGRetriever and Prompt config loading
    from src.rag.retriever import TelemetryRAGRetriever
    from src.llm.prompt import build_multimodal_prompt_with_breakdown

    retriever = TelemetryRAGRetriever()
    assert retriever.max_prompt_tokens == 2400

    custom_yaml.write_text("""
fusion:
  weights:
    trace_leaf: 9.0
  consensus:
    two_modalities_multiplier: 2.0
metrics:
  thresholds:
    z_threshold: 4.5
prompt:
  max_total_tokens: 1800
""")
    custom_retriever = TelemetryRAGRetriever(config_path=custom_yaml)
    assert custom_retriever.max_prompt_tokens == 1800
    assert custom_retriever.metrics_processor.z_threshold == 4.5
    assert custom_retriever.fusion_engine.trace_leaf_weight == 9.0

    _, breakdown = build_multimodal_prompt_with_breakdown(
        run_id="run_cfg_test",
        log_evidences={},
        config_path=custom_yaml,
    )
    assert breakdown["total"] <= 1800



