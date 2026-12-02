#!/usr/bin/env python3
"""
RCAEval Benchmark Ingestion and Quantized Adapter.
Converts raw RCAEval case directories (logs.csv, metrics.json, traces.csv, inject_time.txt)
into unified, validated ObservaSage TelemetrySnapshot instances.

Key Architectural Guarantees:
1. Zero Hardcoding: Dynamically extracts microservices, metrics, and trace call trees.
2. In-Sample Baseline Slicing: Derives normal baselines directly from pre-injection window
   [T_inj - baseline_sec, T_inj] to eliminate workload drift and data leakage.
3. 5-Second Time-Bucket Quantization: Synchronizes heterogeneous clock scrape intervals
   across logs, metrics, and distributed trace spans into aligned timeline slices.
"""

import argparse
import csv
import json
import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    import numpy as np
    import pandas as pd
except ImportError:
    np = None
    pd = None

from src.schemas.telemetry import (
    MetricSeries,
    PipelineRunMeta,
    PipelineStep,
    TelemetryData,
    TelemetrySnapshot,
    TimeBucketSummary,
    Trace,
    TraceSpan,
)


def parse_timestamp_value(raw: Any) -> float:
    """
    Parses various timestamp representations (Unix seconds, ms, us, ns, or ISO-8601 strings)
    into standard Unix epoch float seconds.
    """
    if raw is None:
        return 0.0

    if isinstance(raw, (int, float)):
        val = float(raw)
        # Nanoseconds (> 1e17)
        if val > 1e16:
            return val / 1e9
        # Microseconds (> 1e14)
        if val > 1e13:
            return val / 1e6
        # Milliseconds (> 1e11)
        if val > 1e10:
            return val / 1e3
        return val

    raw_str = str(raw).strip()
    # Try parsing numeric string
    try:
        val = float(raw_str)
        return parse_timestamp_value(val)
    except ValueError:
        pass

    # Parse ISO-8601 or common datetime formats
    for fmt in [
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M:%S.%f",
        "%Y-%m-%d %H:%M:%S",
    ]:
        try:
            dt = datetime.strptime(raw_str, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=UTC)
            return dt.timestamp()
        except ValueError:
            continue

    # Fallback to datetime.fromisoformat if supported
    try:
        dt = datetime.fromisoformat(raw_str.replace("Z", "+00:00"))
        return dt.timestamp()
    except Exception:
        raise ValueError(f"Unable to parse timestamp value: {raw}")


def detect_column(fieldnames: list[str], candidates: list[str]) -> str | None:
    """Finds the first matching candidate in fieldnames (case-insensitive)."""
    norm_map = {fn.strip().lower(): fn for fn in fieldnames}
    for cand in candidates:
        if cand.lower() in norm_map:
            return norm_map[cand.lower()]
    return None


class RCAEvalAdapter:
    """
    Translates raw RCAEval benchmark case folders into validated TelemetrySnapshot models.
    """

    def __init__(
        self,
        baseline_duration_sec: float = 600.0,
        incident_duration_sec: float = 300.0,
        bucket_size_sec: float = 5.0,
        cases_metadata: dict[str, dict[str, Any]] | None = None,
    ):
        self.baseline_duration_sec = baseline_duration_sec
        self.incident_duration_sec = incident_duration_sec
        self.bucket_size_sec = bucket_size_sec
        self.cases_metadata = cases_metadata or {}

    @classmethod
    def load_metadata_registry(cls, registry_path: str | Path) -> dict[str, dict[str, Any]]:
        """Loads cases.parquet or cases.csv if available."""
        path = Path(registry_path)
        if not path.exists():
            return {}

        registry: dict[str, dict[str, Any]] = {}
        if path.suffix == ".parquet" and pd is not None:
            df = pd.read_parquet(path)
            for _, row in df.iterrows():
                row_dict = row.to_dict()
                case_id = str(row_dict.get("case", row_dict.get("case_id", row_dict.get("id", ""))))
                if case_id:
                    registry[case_id] = row_dict
        elif path.suffix == ".csv":
            with open(path, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    case_id = str(row.get("case", row.get("case_id", row.get("id", ""))))
                    if case_id:
                        registry[case_id] = row
        return registry

    def parse_inject_time(self, case_dir: Path) -> float:
        """Reads inject_time.txt from case directory."""
        inject_file = case_dir / "inject_time.txt"
        if not inject_file.exists():
            raise FileNotFoundError(f"Missing inject_time.txt in {case_dir}")

        with open(inject_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
            return parse_timestamp_value(content)

    def parse_logs(
        self, case_dir: Path, inject_time: float
    ) -> tuple[dict[str, list[str]], dict[str, list[str]], list[tuple[float, str]]]:
        """
        Parses logs (logs.parquet or logs.csv) into (baseline_logs, incident_logs, raw_timestamped_logs).
        Returns logs segmented by service and bucketable timestamp pairs.
        """
        baseline_start = inject_time - self.baseline_duration_sec
        incident_end = inject_time + self.incident_duration_sec

        baseline_logs: dict[str, list[str]] = {}
        incident_logs: dict[str, list[str]] = {}
        all_timestamped_logs: list[tuple[float, str]] = []

        logs_parquet = case_dir / "logs.parquet"
        logs_csv = case_dir / "logs.csv"

        if logs_parquet.exists() and pd is not None:
            df = pd.read_parquet(logs_parquet)
            time_col = detect_column(df.columns.tolist(), ["timestamp", "time", "datetime", "ts"])
            service_col = detect_column(df.columns.tolist(), ["container_name", "service", "service_name", "pod", "app"])
            msg_col = detect_column(df.columns.tolist(), ["message", "content", "log", "text", "msg", "body"])

            if time_col and msg_col and len(df) > 0:
                ts_vals = pd.to_numeric(df[time_col], errors="coerce")
                if ts_vals.notna().all():
                    raw_arr = ts_vals.astype(float).values
                    sample_val = float(raw_arr[0])
                    if sample_val > 1e16:
                        ts_arr = raw_arr / 1e9
                    elif sample_val > 1e13:
                        ts_arr = raw_arr / 1e6
                    elif sample_val > 1e10:
                        ts_arr = raw_arr / 1e3
                    else:
                        ts_arr = raw_arr
                else:
                    ts_arr = df[time_col].map(parse_timestamp_value).astype(float).values

                window_mask = (ts_arr >= baseline_start) & (ts_arr <= incident_end)
                ts_win = ts_arr[window_mask]
                df_win = df[window_mask]

                svc_vals = (
                    df_win[service_col].fillna("unknown_service").astype(str).str.strip().tolist()
                    if service_col
                    else ["unknown_service"] * len(df_win)
                )
                msg_vals = df_win[msg_col].fillna("").astype(str).str.strip().tolist()

                for ts, service, msg in zip(ts_win.tolist(), svc_vals, msg_vals):
                    if not service:
                        service = "unknown_service"
                    iso_ts = datetime.fromtimestamp(ts, tz=UTC).isoformat()
                    formatted_line = f"[{iso_ts}] {msg}"

                    all_timestamped_logs.append((ts, service))
                    if ts < inject_time:
                        baseline_logs.setdefault(service, []).append(formatted_line)
                    else:
                        incident_logs.setdefault(service, []).append(formatted_line)
            return baseline_logs, incident_logs, all_timestamped_logs

        if not logs_csv.exists():
            return {}, {}, []

        with open(logs_csv, mode="r", encoding="utf-8", errors="replace") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                return {}, {}, []

            time_col = detect_column(reader.fieldnames, ["time", "timestamp", "datetime", "date", "ts"])
            service_col = detect_column(reader.fieldnames, ["service", "service_name", "pod", "app", "component", "container_name"])
            msg_col = detect_column(reader.fieldnames, ["message", "content", "log", "text", "msg", "body"])

            if not time_col or not msg_col:
                return {}, {}, []

            for row in reader:
                try:
                    ts = parse_timestamp_value(row[time_col])
                except Exception:
                    continue

                service = (row[service_col].strip() if service_col and row.get(service_col) else "unknown_service")
                msg = row[msg_col].strip()
                iso_ts = datetime.fromtimestamp(ts, tz=UTC).isoformat()
                formatted_line = f"[{iso_ts}] {msg}"

                all_timestamped_logs.append((ts, service))

                if baseline_start <= ts < inject_time:
                    baseline_logs.setdefault(service, []).append(formatted_line)
                elif inject_time <= ts <= incident_end:
                    incident_logs.setdefault(service, []).append(formatted_line)

        return baseline_logs, incident_logs, all_timestamped_logs

    def parse_metrics(
        self, case_dir: Path, inject_time: float
    ) -> tuple[list[MetricSeries], list[MetricSeries], list[tuple[float, str]]]:
        """
        Parses metrics (metrics.parquet or metrics.json) into (baseline_metrics, incident_metrics, raw_timestamped_points).
        Handles wide-format Parquet tables and nested JSON dictionaries.
        """
        baseline_start = inject_time - self.baseline_duration_sec
        incident_end = inject_time + self.incident_duration_sec

        flat_series: dict[str, list[list[Any]]] = {}

        metrics_parquet = case_dir / "metrics.parquet"
        metrics_json = case_dir / "metrics.json"

        if metrics_parquet.exists() and pd is not None:
            df = pd.read_parquet(metrics_parquet)
            time_col = "time" if "time" in df.columns else ("timestamp" if "timestamp" in df.columns else None)
            if time_col:
                times = df[time_col].values
                for col in df.columns:
                    if col == time_col:
                        continue
                    vals = df[col].values
                    pts = [[times[i], vals[i]] for i in range(len(times)) if pd.notna(vals[i])]
                    flat_series[col] = pts

        elif metrics_json.exists():
            with open(metrics_json, "r", encoding="utf-8") as f:
                raw_metrics = json.load(f)

            if isinstance(raw_metrics, dict):
                for k1, v1 in raw_metrics.items():
                    if isinstance(v1, dict):
                        for k2, v2 in v1.items():
                            if isinstance(v2, list):
                                flat_series[f"{k1}/{k2}"] = v2
                    elif isinstance(v1, list):
                        flat_series[k1] = v1
            elif isinstance(raw_metrics, list):
                for item in raw_metrics:
                    if isinstance(item, dict):
                        name = item.get("metric", item.get("metric_name", "unknown"))
                        vals = item.get("values", item.get("data", []))
                        if isinstance(vals, list):
                            flat_series[name] = vals

        baseline_metric_series: list[MetricSeries] = []
        incident_metric_series: list[MetricSeries] = []
        all_timestamped_points: list[tuple[float, str]] = []

        for metric_name, points in flat_series.items():
            base_pts: list[dict[str, Any]] = []
            inc_pts: list[dict[str, Any]] = []

            for pt in points:
                if not (isinstance(pt, (list, tuple)) and len(pt) >= 2):
                    continue
                try:
                    ts = parse_timestamp_value(pt[0])
                    val = float(pt[1])
                except (ValueError, TypeError):
                    continue

                service_name = metric_name.split("/")[0] if "/" in metric_name else "system"
                all_timestamped_points.append((ts, service_name))

                pt_dict = {"timestamp": ts, "value": val}
                if baseline_start <= ts < inject_time:
                    base_pts.append(pt_dict)
                elif inject_time <= ts <= incident_end:
                    inc_pts.append(pt_dict)

            if base_pts:
                baseline_metric_series.append(
                    MetricSeries(
                        metric_name=metric_name,
                        query=f"rcaeval:{metric_name}",
                        data=base_pts,
                    )
                )
            if inc_pts:
                incident_metric_series.append(
                    MetricSeries(
                        metric_name=metric_name,
                        query=f"rcaeval:{metric_name}",
                        data=inc_pts,
                    )
                )

        return baseline_metric_series, incident_metric_series, all_timestamped_points

    def parse_traces(
        self, case_dir: Path, inject_time: float
    ) -> tuple[list[Trace], list[Trace], list[tuple[float, str]]]:
        """
        Parses traces (traces.parquet or traces.csv) into (baseline_traces, incident_traces, raw_timestamped_spans).
        Assembles individual span rows into parent-child Trace DAG objects.
        """
        baseline_start = inject_time - self.baseline_duration_sec
        incident_end = inject_time + self.incident_duration_sec

        raw_traces_map: dict[str, list[TraceSpan]] = {}
        all_timestamped_spans: list[tuple[float, str]] = []

        traces_parquet = case_dir / "traces.parquet"
        traces_csv = case_dir / "traces.csv"

        if traces_parquet.exists() and pd is not None:
            df = pd.read_parquet(traces_parquet)
            time_col = detect_column(df.columns.tolist(), ["startTime", "startTimeMillis", "time", "timestamp", "ts"])
            if time_col and len(df) > 0:
                raw_times = df[time_col].astype(float).values
                # Standardize to seconds (nanoseconds >1e16, microseconds >1e13, milliseconds >1e10)
                if raw_times[0] > 1e16:
                    ts_seconds = raw_times / 1e9
                elif raw_times[0] > 1e13:
                    ts_seconds = raw_times / 1e6
                elif raw_times[0] > 1e10:
                    ts_seconds = raw_times / 1e3
                else:
                    ts_seconds = raw_times

                mask = (ts_seconds >= baseline_start) & (ts_seconds <= incident_end)
                df = df[mask]
                ts_filtered = ts_seconds[mask]

                trace_id_col = detect_column(df.columns.tolist(), ["traceID", "trace_id", "id"])

                # Stratified sampling by COMPLETE TRACES (preserves DAG integrity and avoids orphaned spans)
                if trace_id_col and len(df) > 12000:
                    inc_mask = ts_filtered >= inject_time
                    inc_trace_ids = df[inc_mask][trace_id_col].dropna().unique()
                    base_trace_ids = df[~inc_mask][trace_id_col].dropna().unique()

                    # Target up to 500 incident traces and 300 baseline traces
                    target_inc = min(len(inc_trace_ids), 500)
                    target_base = min(len(base_trace_ids), 300)

                    sampled_inc = np.random.default_rng(42).choice(inc_trace_ids, size=target_inc, replace=False) if target_inc > 0 else []
                    sampled_base = np.random.default_rng(42).choice(base_trace_ids, size=target_base, replace=False) if target_base > 0 else []
                    selected_trace_set = set(sampled_inc).union(set(sampled_base))

                    df = df[df[trace_id_col].isin(selected_trace_set)]
                elif not trace_id_col and len(df) > 10000:
                    # Fallback if no traceID exists
                    inc_mask = ts_filtered >= inject_time
                    df_inc = df[inc_mask]
                    df_base = df[~inc_mask]
                    max_inc = min(len(df_inc), 6000)
                    max_base = min(len(df_base), 10000 - max_inc)
                    df = pd.concat(
                        [
                            df_inc.sample(n=max_inc, random_state=42) if max_inc < len(df_inc) else df_inc,
                            df_base.sample(n=max_base, random_state=42) if max_base < len(df_base) else df_base,
                        ]
                    )

            trace_id_col = detect_column(df.columns.tolist(), ["traceID", "trace_id", "id"])
            span_id_col = detect_column(df.columns.tolist(), ["spanID", "span_id"])
            parent_id_col = detect_column(df.columns.tolist(), ["parentSpanID", "parent_id", "parent_span_id"])
            service_col = detect_column(df.columns.tolist(), ["serviceName", "service", "service_name", "app"])
            op_col = detect_column(df.columns.tolist(), ["operationName", "methodName", "operation", "rpc"])
            duration_col = detect_column(df.columns.tolist(), ["duration", "duration_ms", "duration_us"])
            status_col = detect_column(df.columns.tolist(), ["statusCode", "status", "status_code", "error"])

            ts_numeric = pd.to_numeric(df[time_col], errors="coerce")
            if ts_numeric.notna().all():
                raw_times = ts_numeric.astype(float).values
                if len(raw_times) > 0:
                    if raw_times[0] > 1e16:
                        ts_arr = raw_times / 1e9
                    elif raw_times[0] > 1e13:
                        ts_arr = raw_times / 1e6
                    elif raw_times[0] > 1e10:
                        ts_arr = raw_times / 1e3
                    else:
                        ts_arr = raw_times
                else:
                    ts_arr = raw_times
            else:
                ts_arr = df[time_col].map(parse_timestamp_value).astype(float).values

            tr_vals = df[trace_id_col].astype(object).fillna("").astype(str).values if trace_id_col else ["tr_unknown"] * len(df)
            sp_vals = df[span_id_col].astype(object).fillna("").astype(str).values if span_id_col else [""] * len(df)
            p_vals = df[parent_id_col].astype(object).fillna("").astype(str).values if parent_id_col else [""] * len(df)
            svc_vals = df[service_col].astype(object).fillna("").astype(str).values if service_col else ["unknown_service"] * len(df)
            op_vals = df[op_col].astype(object).fillna("").astype(str).values if op_col else ["unknown_op"] * len(df)
            dur_vals = pd.to_numeric(df[duration_col], errors="coerce").fillna(0).astype(int).values if duration_col else np.zeros(len(df), dtype=int)
            st_vals = df[status_col].astype(object).fillna("").astype(str).values if status_col else [""] * len(df)

            for i in range(len(df)):
                ts = float(ts_arr[i])
                trace_id = str(tr_vals[i]).strip()
                if not trace_id or trace_id.lower() in ("nan", "none", "null", "<na>"):
                    trace_id = "tr_unknown"

                span_id = str(sp_vals[i]).strip()
                if not span_id or span_id.lower() in ("nan", "none", "null", "<na>"):
                    span_id = f"{trace_id}_{len(all_timestamped_spans)}"

                parent_id = str(p_vals[i]).strip()
                if not parent_id or parent_id.lower() in ("", "none", "null", "0", "<na>", "nan"):
                    parent_id = None

                service = str(svc_vals[i]).strip()
                if not service or service.lower() in ("", "<na>", "nan"):
                    service = "unknown_service"

                operation = str(op_vals[i]).strip()
                if not operation or operation.lower() in ("", "<na>", "nan"):
                    operation = "unknown_op"

                dur_us = int(dur_vals[i])

                st = str(st_vals[i]).strip().lower()
                tags: list[dict[str, Any]] = [
                    {"key": "service.name", "value": service},
                    {"key": "operation.name", "value": operation},
                ]
                if st in ["error", "500", "502", "503", "504", "true", "1", "fail"]:
                    tags.append({"key": "error", "value": True})
                if st.isdigit():
                    tags.append({"key": "http.status_code", "value": int(st)})

                references = []
                if parent_id:
                    references.append({"refType": "CHILD_OF", "traceID": trace_id, "spanID": parent_id})

                start_time_us = int(ts * 1e6)
                span = TraceSpan(
                    traceID=trace_id,
                    spanID=span_id,
                    operationName=operation,
                    references=references,
                    startTime=start_time_us,
                    duration=dur_us,
                    tags=tags,
                )
                raw_traces_map.setdefault(trace_id, []).append(span)
                all_timestamped_spans.append((ts, service))

        elif traces_csv.exists():
            with open(traces_csv, mode="r", encoding="utf-8", errors="replace") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    return [], [], []

                time_col = detect_column(reader.fieldnames, ["time", "timestamp", "start_time", "startTime", "ts"])
                trace_id_col = detect_column(reader.fieldnames, ["trace_id", "traceID", "traceId", "id"])
                span_id_col = detect_column(reader.fieldnames, ["span_id", "spanID", "spanId"])
                parent_id_col = detect_column(reader.fieldnames, ["parent_id", "parent_span_id", "parentSpanID", "parentId"])
                service_col = detect_column(reader.fieldnames, ["service", "service_name", "serviceName", "app"])
                op_col = detect_column(reader.fieldnames, ["operation", "operation_name", "operationName", "rpc", "method"])
                duration_col = detect_column(reader.fieldnames, ["duration", "duration_ms", "duration_us", "latency"])
                status_col = detect_column(reader.fieldnames, ["status", "status_code", "statusCode", "error", "has_error"])

                if not time_col or not trace_id_col:
                    return [], [], []

                row_idx = 0
                for row in reader:
                    row_idx += 1
                    try:
                        ts = parse_timestamp_value(row[time_col])
                    except Exception:
                        continue

                    trace_id = row[trace_id_col].strip()
                    span_id = (
                        row[span_id_col].strip()
                        if span_id_col and row.get(span_id_col)
                        else f"{trace_id}_{row_idx}"
                    )
                    parent_id = (
                        row[parent_id_col].strip()
                        if parent_id_col and row.get(parent_id_col)
                        else None
                    )
                    if parent_id in ("", "none", "null", "None", "0"):
                        parent_id = None

                    service = (
                        row[service_col].strip()
                        if service_col and row.get(service_col)
                        else "unknown_service"
                    )
                    operation = (
                        row[op_col].strip()
                        if op_col and row.get(op_col)
                        else "unknown_op"
                    )

                    duration_us = 0
                    if duration_col and row.get(duration_col):
                        try:
                            dur_val = float(row[duration_col])
                            if dur_val < 100000 and "ms" in duration_col.lower():
                                duration_us = int(dur_val * 1000)
                            else:
                                duration_us = int(dur_val)
                        except ValueError:
                            duration_us = 0

                    tags: list[dict[str, Any]] = [
                        {"key": "service.name", "value": service},
                        {"key": "operation.name", "value": operation},
                    ]
                    if status_col and row.get(status_col):
                        st = str(row[status_col]).strip().lower()
                        if st in ["error", "500", "502", "503", "504", "true", "1", "fail", "failed"]:
                            tags.append({"key": "error", "value": True})
                        if st.isdigit():
                            tags.append({"key": "http.status_code", "value": int(st)})

                    references = []
                    if parent_id:
                        references.append({"refType": "CHILD_OF", "traceID": trace_id, "spanID": parent_id})

                    start_time_us = int(ts * 1e6)
                    span = TraceSpan(
                        traceID=trace_id,
                        spanID=span_id,
                        operationName=operation,
                        references=references,
                        startTime=start_time_us,
                        duration=duration_us,
                        tags=tags,
                    )

                    raw_traces_map.setdefault(trace_id, []).append(span)
                    all_timestamped_spans.append((ts, service))

        baseline_traces: list[Trace] = []
        incident_traces: list[Trace] = []

        for trace_id, spans in raw_traces_map.items():
            if not spans:
                continue
            min_ts_sec = min(s.startTime for s in spans) / 1e6
            trace_obj = Trace(traceID=trace_id, spans=spans)

            if baseline_start <= min_ts_sec < inject_time:
                baseline_traces.append(trace_obj)
            elif inject_time <= min_ts_sec <= incident_end:
                incident_traces.append(trace_obj)

        return baseline_traces, incident_traces, all_timestamped_spans

    def compute_time_buckets(
        self,
        inject_time: float,
        timestamped_logs: list[tuple[float, str]],
        timestamped_metrics: list[tuple[float, str]],
        timestamped_spans: list[tuple[float, str]],
    ) -> list[TimeBucketSummary]:
        """
        Quantizes events across all signals into discrete time buckets
        aligned to inject_time. Negative indices represent pre-injection baseline buckets.
        """
        min_time = inject_time - self.baseline_duration_sec
        max_time = inject_time + self.incident_duration_sec

        bucket_data: dict[int, dict[str, Any]] = {}

        def add_event(ts: float, svc: str, kind: str):
            if ts < min_time or ts > max_time:
                return
            b_idx = int((ts - inject_time) // self.bucket_size_sec)
            if b_idx not in bucket_data:
                b_start = inject_time + (b_idx * self.bucket_size_sec)
                b_end = b_start + self.bucket_size_sec
                bucket_data[b_idx] = {
                    "bucket_index": b_idx,
                    "start_timestamp": b_start,
                    "end_timestamp": b_end,
                    "log_count": 0,
                    "metric_points_count": 0,
                    "span_count": 0,
                    "services": set(),
                }
            entry = bucket_data[b_idx]
            if kind == "log":
                entry["log_count"] += 1
            elif kind == "metric":
                entry["metric_points_count"] += 1
            elif kind == "span":
                entry["span_count"] += 1
            if svc and svc != "unknown_service":
                entry["services"].add(svc)

        for ts, svc in timestamped_logs:
            add_event(ts, svc, "log")
        for ts, svc in timestamped_metrics:
            add_event(ts, svc, "metric")
        for ts, svc in timestamped_spans:
            add_event(ts, svc, "span")

        summaries: list[TimeBucketSummary] = []
        for b_idx in sorted(bucket_data.keys()):
            data = bucket_data[b_idx]
            summaries.append(
                TimeBucketSummary(
                    bucket_index=b_idx,
                    start_timestamp=data["start_timestamp"],
                    end_timestamp=data["end_timestamp"],
                    log_count=data["log_count"],
                    metric_points_count=data["metric_points_count"],
                    span_count=data["span_count"],
                    services_involved=sorted(list(data["services"])),
                )
            )

        return summaries

    def extract_ground_truth(self, case_dir: Path) -> dict[str, Any]:
        """
        Retrieves ground truth labels for the case directory:
        1. Checks cases.parquet / cases.csv metadata registry.
        2. Fallbacks to folder naming convention: {dataset}_{service}_{fault}_{instance}
        """
        case_id = case_dir.name

        # Auto-load registry from parent directory if not already loaded
        if not self.cases_metadata:
            parent_reg = case_dir.parent / "cases.parquet"
            if parent_reg.exists():
                self.cases_metadata = self.load_metadata_registry(parent_reg)

        # 1. Check loaded registry
        res_gt: dict[str, Any] = {}
        if case_id in self.cases_metadata:
            meta = self.cases_metadata[case_id]
            res_gt = {
                "case_id": case_id,
                "ground_truth_service": meta.get("root_cause_service", meta.get("service", "")),
                "ground_truth_fault_type": meta.get("fault", meta.get("fault_type", "")),
                "benchmark": meta.get("system", meta.get("benchmark", "")),
                "dataset": meta.get("dataset", ""),
            }
        else:
            # 2. Parse from folder name: e.g. re2ob_checkoutservice_cpu_1
            parts = case_id.split("_")
            gt_service = "unknown"
            gt_fault = "unknown"
            dataset = parts[0] if parts else "unknown"
            benchmark = "unknown"

            if len(parts) >= 4:
                if parts[-1].isdigit() and len(parts) == 4:
                    dataset = parts[0]
                    gt_service = parts[1]
                    gt_fault = parts[2].upper()
                else:
                    dataset = parts[0]
                    benchmark = parts[1]
                    gt_service = parts[2]
                    gt_fault = parts[3].upper()

            res_gt = {
                "case_id": case_id,
                "ground_truth_service": gt_service,
                "ground_truth_fault_type": gt_fault,
                "benchmark": benchmark,
                "dataset": dataset,
            }

        # Include inject_time if inject_time.txt exists
        try:
            inj = self.parse_inject_time(case_dir)
            res_gt["inject_time"] = inj
        except Exception:
            res_gt["inject_time"] = None

        return res_gt

    def convert_case(self, case_dir: str | Path) -> tuple[TelemetrySnapshot, dict[str, Any]]:
        """
        Converts a single RCAEval case folder into a validated TelemetrySnapshot
        and companion ground truth dictionary.
        """
        case_path = Path(case_dir).resolve()
        case_id = case_path.name

        # 1. Inject Time
        inject_time = self.parse_inject_time(case_path)

        # 2. Signal Extraction
        base_logs, inc_logs, ts_logs = self.parse_logs(case_path, inject_time)
        base_metrics, inc_metrics, ts_metrics = self.parse_metrics(case_path, inject_time)
        base_traces, inc_traces, ts_traces = self.parse_traces(case_path, inject_time)

        # 3. Time Bucket Quantization
        time_buckets = self.compute_time_buckets(inject_time, ts_logs, ts_metrics, ts_traces)

        # 4. Ground Truth
        gt_info = self.extract_ground_truth(case_path)
        gt_info["inject_time_unix"] = inject_time

        # 5. Pipeline Run Metadata
        meta = PipelineRunMeta(
            run_id=case_id,
            scenario=f"rcaeval_{gt_info.get('ground_truth_fault_type', 'incident').lower()}",
            status="FAILED",
            start_time=datetime.fromtimestamp(inject_time - self.baseline_duration_sec, tz=UTC),
            end_time=datetime.fromtimestamp(inject_time + self.incident_duration_sec, tz=UTC),
            duration_seconds=self.baseline_duration_sec + self.incident_duration_sec,
            error_message=f"RCAEval injected fault: {gt_info.get('ground_truth_fault_type')}",
            steps=[
                PipelineStep(step="baseline_workload", status_code=200, duration_ms=self.baseline_duration_sec * 1000),
                PipelineStep(step="fault_injection", status_code=500, duration_ms=self.incident_duration_sec * 1000),
            ],
        )

        snapshot = TelemetrySnapshot(
            run_id=case_id,
            metadata=meta,
            captured_at=datetime.fromtimestamp(inject_time, tz=UTC),
            inject_time=inject_time,
            time_buckets=time_buckets,
            ground_truth_service=gt_info.get("ground_truth_service"),
            ground_truth_fault_type=gt_info.get("ground_truth_fault_type"),
            telemetry=TelemetryData(
                logs=inc_logs,
                metrics=inc_metrics,
                traces=inc_traces,
            ),
            baseline=TelemetryData(
                logs=base_logs,
                metrics=base_metrics,
                traces=base_traces,
            ),
        )

        return snapshot, gt_info

    def save_case(
        self,
        case_dir: str | Path,
        output_dir: str | Path = "data/runs/failed",
    ) -> tuple[Path, Path]:
        """Converts case and saves snapshot & ground_truth JSON files."""
        snapshot, gt_info = self.convert_case(case_dir)
        out_path = Path(output_dir).resolve()
        out_path.mkdir(parents=True, exist_ok=True)

        snapshot_file = out_path / f"{snapshot.run_id}_telemetry.json"
        gt_file = out_path / f"{snapshot.run_id}_ground_truth.json"

        with open(snapshot_file, "w", encoding="utf-8") as f:
            f.write(snapshot.model_dump_json(indent=2))

        with open(gt_file, "w", encoding="utf-8") as f:
            json.dump(gt_info, f, indent=2)

        return snapshot_file, gt_file


def main():
    parser = argparse.ArgumentParser(description="ObservaSage RCAEval Benchmark Ingestion Adapter")
    parser.add_argument("--case-dir", type=str, help="Path to single RCAEval case folder")
    parser.add_argument("--cases-root", type=str, help="Directory containing multiple RCAEval case folders")
    parser.add_argument("--registry-file", type=str, default="data/ground_truth/rcaeval/cases.parquet", help="Path to cases.parquet/csv")
    parser.add_argument("--output-dir", type=str, default="data/runs/failed", help="Output directory for JSON snapshots")
    parser.add_argument("--baseline-sec", type=float, default=600.0, help="Pre-injection baseline window seconds (default: 600)")
    parser.add_argument("--incident-sec", type=float, default=300.0, help="Post-injection incident window seconds (default: 300)")
    parser.add_argument("--bucket-sec", type=float, default=5.0, help="Time bucket quantization seconds (default: 5.0)")

    args = parser.parse_args()

    registry = {}
    if os.path.exists(args.registry_file):
        registry = RCAEvalAdapter.load_metadata_registry(args.registry_file)

    adapter = RCAEvalAdapter(
        baseline_duration_sec=args.baseline_sec,
        incident_duration_sec=args.incident_sec,
        bucket_size_sec=args.bucket_sec,
        cases_metadata=registry,
    )

    targets: list[Path] = []
    if args.case_dir:
        targets.append(Path(args.case_dir))
    elif args.cases_root:
        root = Path(args.cases_root)
        for child in sorted(root.iterdir()):
            if child.is_dir() and (child / "inject_time.txt").exists():
                targets.append(child)

    if not targets:
        print("No valid RCAEval case directories found. Provide --case-dir or --cases-root.")
        return

    print(f"Found {len(targets)} RCAEval case(s) to process. Converting to {args.output_dir}...")
    for idx, case_path in enumerate(targets, 1):
        try:
            s_file, g_file = adapter.save_case(case_path, output_dir=args.output_dir)
            print(f"[{idx}/{len(targets)}] Converted: {case_path.name} -> {s_file.name}")
        except Exception as e:
            print(f"[{idx}/{len(targets)}] ERROR converting {case_path.name}: {e}")


if __name__ == "__main__":
    main()
