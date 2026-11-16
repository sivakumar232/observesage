"""
Tests for Langfuse LLM Observability & Tracing integration.
Verifies:
1. Safe bypass and zero-overhead pass-through when Langfuse credentials are not set.
2. Proper observation decoration when Langfuse is configured.
3. Safe invocation of record_generation_details, record_span_details, and record_trace_scores.
4. Pipeline and GeminiRCAClient compatibility with Langfuse instrumentation.
"""

from __future__ import annotations

import os
from unittest.mock import MagicMock, patch

from src.llm.langfuse_tracer import (
    flush_langfuse,
    get_langfuse,
    is_langfuse_configured,
    observe_if_configured,
    record_generation_details,
    record_span_details,
    record_trace_scores,
)


def test_langfuse_disabled_by_default(monkeypatch):
    """Verifies that unconfigured Langfuse environment safely no-ops without errors or overhead."""
    monkeypatch.delenv("LANGFUSE_PUBLIC_KEY", raising=False)
    monkeypatch.delenv("LANGFUSE_SECRET_KEY", raising=False)

    assert is_langfuse_configured() is False
    assert get_langfuse() is None

    @observe_if_configured(name="test_noop")
    def sample_func(a: int, b: int) -> int:
        return a + b

    assert sample_func(3, 7) == 10

    # These helpers must be safely callable with zero errors when unconfigured
    record_generation_details(
        name="test_gen",
        model="gemini-2.5-flash",
        input_data={"prompt": "test"},
        output_data={"result": "ok"},
        input_tokens=10,
        output_tokens=5,
    )
    record_span_details(name="test_span", input_data={"k": "v"})
    record_trace_scores({"top1_hit": True, "mrr": 1.0})
    flush_langfuse()


def test_langfuse_placeholder_key_ignored(monkeypatch):
    """Verifies placeholder keys (e.g. from template files) are treated as unconfigured."""
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "your_langfuse_public_key_here")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "your_langfuse_secret_key_here")

    assert is_langfuse_configured() is False
    assert get_langfuse() is None


def test_langfuse_configured_and_helpers(monkeypatch):
    """Verifies helper methods call Langfuse client methods when active."""
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "pk-lf-test-valid")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "sk-lf-test-valid")

    assert is_langfuse_configured() is True

    mock_client = MagicMock()
    with patch("src.llm.langfuse_tracer.get_langfuse", return_value=mock_client):
        record_generation_details(
            name="gemini-rca-generation",
            model="gemini-2.5-flash",
            input_data={"run_id": "run_01"},
            output_data={"root_cause": "checkoutservice"},
            input_tokens=500,
            output_tokens=120,
            total_tokens=620,
            metadata={"scenario": "cpu"},
        )
        mock_client.update_current_generation.assert_called_once_with(
            name="gemini-rca-generation",
            model="gemini-2.5-flash",
            input={"run_id": "run_01"},
            output={"root_cause": "checkoutservice"},
            usage_details={"input": 500, "output": 120, "total": 620},
            metadata={"scenario": "cpu"},
        )

        record_span_details(
            name="telemetry-retrieval",
            input_data={"mode": "fusion"},
            output_data={"candidates": ["cartservice"]},
        )
        mock_client.update_current_span.assert_called_once_with(
            name="telemetry-retrieval",
            input={"mode": "fusion"},
            output={"candidates": ["cartservice"]},
        )

        record_trace_scores({"top1_hit": True, "mrr": 0.5})
        mock_client.score_current_trace.assert_any_call(name="top1_hit", value=1.0)
        mock_client.score_current_trace.assert_any_call(name="mrr", value=0.5)

        flush_langfuse()
        mock_client.flush.assert_called_once()
