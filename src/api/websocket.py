"""
WebSocket streaming endpoint for live ObservaSage RCA diagnosis progress.
"""

from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from src.api.routes import artifact_to_api_payload
from src.pipeline.orchestrator import ALL_MODES, ObservaSagePipeline

_logger = logging.getLogger(__name__)

ws_router = APIRouter(tags=["WebSocket"])


@ws_router.websocket("/ws/diagnose")
async def websocket_diagnose(websocket: WebSocket) -> None:
    await websocket.accept()
    cases_root: Path = websocket.app.state.cases_root
    results_dir: Path = websocket.app.state.results_dir

    try:
        raw = await websocket.receive_text()
        payload = json.loads(raw)
        case_id = str(payload.get("case_id", "")).strip()
        mode = str(payload.get("mode", "fusion")).strip()
        use_llm = bool(payload.get("use_llm", False))
        force_recompute = bool(payload.get("force_recompute", False))

        if not case_id or "/" in case_id or "\\" in case_id or ".." in case_id:
            await websocket.send_json({"stage": "error", "detail": "Invalid case_id"})
            await websocket.close(code=1008)
            return

        if mode not in ALL_MODES:
            await websocket.send_json({"stage": "error", "detail": f"Unsupported mode '{mode}'"})
            await websocket.close(code=1008)
            return

        case_dir = (cases_root / case_id).resolve()
        if not case_dir.is_relative_to(cases_root.resolve()) or not case_dir.is_dir():
            await websocket.send_json({"stage": "error", "detail": f"Case '{case_id}' not found"})
            await websocket.close(code=1008)
            return

        # --- Check persisted CaseAnalysisArtifact cache first ---
        if not force_recompute and not use_llm:
            cached_art = await asyncio.to_thread(ObservaSagePipeline.load_artifact, results_dir, case_id, mode)
            if cached_art is not None:
                await websocket.send_json({
                    "stage": "complete",
                    "found": True,
                    **artifact_to_api_payload(cached_art),
                })
                return

        # --- Live Unified Tri-Modal Pipeline (Dump all 3 simultaneously) ---
        pipeline = ObservaSagePipeline(cases_root=cases_root, use_llm=use_llm)

        # --- Stage 1: Ingest All 3 Telemetry Modalities ---
        pipeline = ObservaSagePipeline(cases_root=cases_root, use_llm=use_llm)
        snapshot, gt_info = await asyncio.to_thread(pipeline.load_case, case_dir)

        total_log_lines = sum(len(lines) for lines in snapshot.logs.values())
        telemetry_counts = {
            "log_lines": total_log_lines,
            "log_services": len(snapshot.logs),
            "metrics": len(snapshot.metrics),
            "traces": len(snapshot.traces),
            "fault_type": gt_info.get("ground_truth_fault_type", "unknown"),
        }
        await websocket.send_json({
            "stage": "ingesting",
            "progress": 35,
            "message": f"Ingested all 3 signals: {total_log_lines:,} log lines, {len(snapshot.metrics)} metrics, {len(snapshot.traces)} traces.",
            "log": f"Quantized all 3 modalities: Logs ({total_log_lines:,} lines across {len(snapshot.logs)} services) + Metrics ({len(snapshot.metrics)} PromQL series) + Traces ({len(snapshot.traces)} DAG spans).",
            "counts": telemetry_counts,
        })

        # --- Stage 2: Unified Tri-Modal Retrieval ---
        await websocket.send_json({
            "stage": "retrieving",
            "progress": 65,
            "message": f"Running Telemetry-RAG ({mode}) across {len(snapshot.logs)} log services, {len(snapshot.metrics)} metrics, {len(snapshot.traces)} traces...",
            "log": "Executing Unified Tri-Modal Retrieval: LogSage template diffing + Metric Z-scores + Trace span DAG leaf extraction simultaneously...",
        })
        active_mode = "fusion" if mode == "fusion" else mode
        rag_ctx = await asyncio.to_thread(pipeline.retrieve_context, snapshot, mode=active_mode)

        # Extract combined evidence from all 3 modalities
        novel_templates = sum(ev.novel_templates_count for ev in rag_ctx.log_evidences.values()) if rag_ctx.log_evidences else 0
        snippets_count = sum(len(ev.snippets) for ev in rag_ctx.log_evidences.values()) if rag_ctx.log_evidences else 0
        alert_count = len(rag_ctx.metric_evidence.alerts) if rag_ctx.metric_evidence else 0
        has_oom = getattr(rag_ctx.metric_evidence, "has_oom_alert", False) if rag_ctx.metric_evidence else False
        leaf_culprit = rag_ctx.trace_evidence.culprit_service if rag_ctx.trace_evidence else "None"
        top_cand = rag_ctx.candidate_services[0] if rag_ctx.candidate_services else "unknown"

        # --- Stage 3: Tri-Modal Fusion & Prompt Assembly ---
        await websocket.send_json({
            "stage": "fusing",
            "progress": 85,
            "message": f"Fusing signals (top candidate: {top_cand}, {rag_ctx.token_count} tokens)...",
            "log": f"Tri-Modal Triangulation: Logs ({novel_templates} templates) | Metrics ({alert_count} alerts, OOM={has_oom}) | Traces (Leaf: {leaf_culprit}) -> Fused candidate: '{top_cand}'.",
            "evidence": {
                "type": "fusion",
                "detail": f"Fused All 3: Logs ({novel_templates} templates) + Metrics ({alert_count} alerts) + Traces ({leaf_culprit})",
            },
        })

        # --- Stage 3: Diagnosis & Persistence ---
        _, _, artifact = await asyncio.to_thread(
            pipeline.run_case_full,
            case_dir=case_dir,
            mode=active_mode,  # type: ignore[arg-type]
            snapshot=snapshot,
            gt_info=gt_info,
            rag_ctx=rag_ctx,
        )
        await asyncio.to_thread(pipeline.save_artifact, artifact, results_dir)

        pred_culprit = artifact.report.root_cause_service if artifact.report else "unknown"
        conf = artifact.report.confidence_score if artifact.report else 0.0
        await websocket.send_json({
            "stage": "complete",
            "progress": 100,
            "message": f"Diagnosis complete! Culprit: '{pred_culprit}' (Confidence: {conf:.1%})",
            "log": f"Diagnosis complete. Artifact persisted to results/artifacts/{case_id}/{active_mode}.json",
            "found": True,
            **artifact_to_api_payload(artifact),
        })
    except WebSocketDisconnect:
        return
    except Exception as exc:
        _logger.exception("WebSocket diagnosis failed: %s", exc)
        try:
            await websocket.send_json({"stage": "error", "detail": str(exc)})
            await websocket.close(code=1011)
        except Exception:
            pass
