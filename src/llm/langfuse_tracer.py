"""
Langfuse LLM Observability & Tracing for ObservaSage.
Follows Langfuse best practices:
- Proper observation types: root trace, retriever span, generation span
- Model and token usage attribution
- Metric scoring (Top-1 hit, Top-3 hit, MRR)
- Safe zero-overhead bypass when Langfuse is unconfigured
"""

from __future__ import annotations

import inspect
import logging
import os
from functools import wraps
from typing import Any, Callable

_logger = logging.getLogger(__name__)


def is_langfuse_configured() -> bool:
    """Returns True if Langfuse public and secret keys are configured in the environment."""
    if os.getenv("OBSERVASAGE_DISABLE_LANGFUSE", "").lower() in ("1", "true", "yes"):
        return False
    if os.getenv("LANGFUSE_ENABLED", "").lower() in ("0", "false", "no"):
        return False

    pub = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    sec = os.getenv("LANGFUSE_SECRET_KEY", "").strip()

    # Automatically map LANGFUSE_BASE_URL to LANGFUSE_HOST if missing
    if "LANGFUSE_BASE_URL" in os.environ and "LANGFUSE_HOST" not in os.environ:
        os.environ["LANGFUSE_HOST"] = os.environ["LANGFUSE_BASE_URL"]

    return bool(pub and sec and not pub.startswith("your_") and not sec.startswith("your_"))


def get_langfuse():
    """Returns the initialized Langfuse client if configured and available, else None."""
    if not is_langfuse_configured():
        return None
    try:
        from langfuse import get_client

        return get_client()
    except Exception as exc:
        _logger.debug("Langfuse client unavailable: %s", exc)
        return None


def flush_langfuse() -> None:
    """Flushes queued Langfuse events safely."""
    client = get_langfuse()
    if client is not None:
        try:
            client.flush()
        except Exception as exc:
            _logger.debug("Langfuse flush ignored: %s", exc)


def observe_if_configured(**kwargs: Any) -> Callable:
    """
    Decorator that applies langfuse.observe dynamically when Langfuse credentials are configured.
    When unconfigured, executes directly with zero overhead, zero warnings, and no client initialization.
    Supports both synchronous and asynchronous functions.
    """

    def decorator(fn: Callable) -> Callable:
        lazy_observed: Callable | None = None

        if inspect.iscoroutinefunction(fn):

            @wraps(fn)
            async def async_wrapper(*args: Any, **func_kwargs: Any) -> Any:
                nonlocal lazy_observed
                if is_langfuse_configured():
                    if lazy_observed is None:
                        try:
                            from langfuse import observe

                            lazy_observed = observe(**kwargs)(fn)
                        except Exception as exc:
                            _logger.debug("Failed to initialize langfuse.observe: %s", exc)
                            lazy_observed = fn
                    return await lazy_observed(*args, **func_kwargs)
                return await fn(*args, **func_kwargs)

            return async_wrapper

        @wraps(fn)
        def sync_wrapper(*args: Any, **func_kwargs: Any) -> Any:
            nonlocal lazy_observed
            if is_langfuse_configured():
                if lazy_observed is None:
                    try:
                        from langfuse import observe

                        lazy_observed = observe(**kwargs)(fn)
                    except Exception as exc:
                        _logger.debug("Failed to initialize langfuse.observe: %s", exc)
                        lazy_observed = fn
                return lazy_observed(*args, **func_kwargs)
            return fn(*args, **func_kwargs)

        return sync_wrapper

    return decorator


def record_generation_details(
    name: str,
    model: str,
    input_data: Any,
    output_data: Any,
    input_tokens: int = 0,
    output_tokens: int = 0,
    total_tokens: int = 0,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Records generation details on the current Langfuse observation if active."""
    client = get_langfuse()
    if client is None:
        return
    try:
        tot = total_tokens or (input_tokens + output_tokens)
        client.update_current_generation(
            name=name,
            model=model,
            input=input_data,
            output=output_data,
            usage_details={
                "input": max(0, input_tokens),
                "output": max(0, output_tokens),
                "total": max(0, tot),
            },
            metadata=metadata or {},
        )
    except Exception as exc:
        _logger.debug("Failed to update Langfuse generation: %s", exc)


def record_span_details(
    name: str,
    input_data: Any = None,
    output_data: Any = None,
    metadata: dict[str, Any] | None = None,
) -> None:
    """Records span details on the current Langfuse observation if active."""
    client = get_langfuse()
    if client is None:
        return
    try:
        kwargs: dict[str, Any] = {"name": name}
        if input_data is not None:
            kwargs["input"] = input_data
        if output_data is not None:
            kwargs["output"] = output_data
        if metadata:
            kwargs["metadata"] = metadata
        client.update_current_span(**kwargs)
    except Exception as exc:
        _logger.debug("Failed to update Langfuse span: %s", exc)


def record_trace_scores(scores: dict[str, float | int | bool]) -> None:
    """Records evaluation scores (e.g. top1_hit, top3_hit, mrr) on the current Langfuse trace."""
    client = get_langfuse()
    if client is None:
        return
    try:
        for name, val in scores.items():
            numeric_val = float(val) if not isinstance(val, bool) else (1.0 if val else 0.0)
            client.score_current_trace(name=name, value=numeric_val)
    except Exception as exc:
        _logger.debug("Failed to record Langfuse trace scores: %s", exc)
