PROYECTO: AI-Developer

FASE ACTUAL
Runtime V2

SUBFASE COMPLETADA
V2.1.F — Metrics by Tool Name

---

CONTEXTO

AI-Developer es un runtime para un agente autónomo que ejecuta tareas de desarrollo dentro de un workspace sandbox.

Arquitectura actual:

Goal
↓
GoalInterpreter
↓
Planner
↓
RunOrchestrator
↓
Tool Execution
↓
EventEmitter
↓
EventStore
↓
MetricsQueryService
↓
API

---

ESTADO ACTUAL

El runtime es estable.

Observabilidad implementada.

Métricas disponibles:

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


Ejemplo:


{
"read_file": {
"calls_total": 12,
"completed_total": 12,
"failed_total": 0,
"blocked_total": 0,
"timed_out_total": 0,
"avg_duration_ms": 8,
"max_duration_ms": 15,
"min_duration_ms": 3
}
}


Policy-blocked tools now emit terminal event:


tool_call_blocked


This ensures blocked tool calls are observable.

---

OBJETIVO DE LA PRÓXIMA SESIÓN

Improve runtime intelligence.

Potential next step:

Runtime V2.2 — Execution Intelligence

Possible directions:

Tool usage ranking  
Planner feedback from runtime metrics  
Retry strategies for transient tool failures  
Persistent event store for observability

---

CRITERIO DE ÉXITO

The runtime should begin using its own metrics to improve decision making.

This moves the system from:

Observable runtime

to

Self-improving runtime.
