# AI-Developer — Session Log
Date: 2026-03-16
Phase: Runtime V2
Subphase Completed: V2.1.F — Metrics by Tool Name

## Session Goal

Implement tool-level observability in the runtime.

The objective was to extend the metrics system so that runtime metrics can be analyzed per tool name.

Questions this feature enables:

- Which tool is used most
- Which tool fails most
- Which tool is blocked most
- Which tool is slowest

This builds on the previous subphase:

V2.1.E — Tool Latency Metrics

---

# Architecture Context

Runtime flow:

Goal  
↓  
GoalInterpreter  
↓  
Planner  
↓  
RuntimeController (RunOrchestrator)  
↓  
Tool Execution  
↓  
EventEmitter  
↓  
EventStore (InMemoryStore)  
↓  
MetricsQueryService  
↓  
API

Metrics are computed from terminal tool events.

Terminal events:

- tool_call_completed
- tool_call_failed
- tool_call_blocked
- tool_call_timeout

---

# Major Changes Implemented

## 1 — Runtime Event Fix

Previously a tool blocked by policy emitted:


policy_check_blocked


but did **not emit a terminal tool event**.

This meant:

- tools_blocked metric existed
- but could never increment

Fix implemented:

RunOrchestrator now emits:


tool_call_blocked


with payload:


tool_name
status
error_code
error_message
duration_ms
payload


This makes blocked tools observable.

---

# 2 — Tool Breakdown Metrics

Implemented aggregation by tool name.

Location:


app/state/memory_store.py


New aggregation:


tools_breakdown


Structure:


{
tool_name: {
calls_total
completed_total
failed_total
blocked_total
timed_out_total
avg_duration_ms
max_duration_ms
min_duration_ms
}
}


The aggregation derives from terminal events.

---

# 3 — API Exposure

Metrics now expose tool breakdown.

Endpoints:


GET /metrics/system
GET /metrics/runs
GET /metrics/runs/{run_id}


Responses include:


tools_breakdown


---

# 4 — Schema Extensions

New schema:


ToolMetricsBreakdownItem


Added to:


MetricsRunResponse
MetricsSystemResponse


---

# 5 — Tests Added

New unit test:


tests/unit/test_metrics_tool_breakdown.py


Coverage includes:

- per-tool aggregation
- duration calculations
- global aggregation across runs

All tests pass.

---

# Test Status


pytest -q


Result:


....x.......................


Expected xfail remains.

All new metrics tests pass.

---

# Runtime Capabilities After This Session

Observability now supports:

Global metrics

- runs_total
- runs_completed
- runs_failed

Tool metrics

- tool_calls_total
- tools_completed
- tools_failed
- tools_blocked
- tools_timed_out

Latency metrics

- tool_avg_duration_ms
- tool_max_duration_ms
- tool_min_duration_ms

Tool-level metrics


tools_breakdown


---

# Technical Notes

Tool breakdown aggregation occurs dynamically from events.

No persistent read model yet.

Metrics remain computed from the event store.

Future improvement:

Possible materialized read models for metrics.

---

# Phase Status

Runtime V2 Observability is now **feature-complete for baseline metrics**.

Completed subphases:

V2.1.A — Metrics Baseline  
V2.1.B — Run Metrics Endpoint  
V2.1.C — System Metrics Endpoint  
V2.1.D — Error Metrics  
V2.1.E — Tool Latency Metrics  
V2.1.F — Metrics by Tool Name

Observability layer now provides:

- global runtime metrics
- run-level metrics
- tool-level metrics
- latency metrics

---

# Session Result

Runtime V2 observability is now production-grade for the current architecture.

The system can now analyze tool behaviour and runtime performance.

Next work should focus on:

- planner/runtime intelligence
- execution robustness
- future persistence layer
