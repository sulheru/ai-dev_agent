# AI-Developer — Changelog

## 2026-03-12

### Runtime V2

#### V2.1.E — Tool Latency Metrics
Se añaden métricas de latencia de tools a nivel de run y sistema.

Nuevas métricas expuestas:

Por run:
- tool_avg_duration_ms
- tool_max_duration_ms
- tool_min_duration_ms

Por sistema:
- tool_avg_duration_ms
- tool_max_duration_ms
- tool_min_duration_ms

Cambios técnicos:

- Extensión de agregación en `app/state/memory_store.py`
- Extensión de `MetricsRunResponse`
- Actualización de tests de integración de métricas
- Reutilización de `duration_ms` ya presente en `ToolExecutionResult`
- Reutilización de `duration_ms` ya propagado en eventos terminales de tool

Eventos terminales considerados para agregación:
- tool_call_completed
- tool_call_failed
- tool_call_blocked
- tool_call_timeout

Impacto:

- Observabilidad de rendimiento real por ejecución de tool
- Capacidad para detectar latencias anómalas
- Base preparada para métricas por nombre de tool en la siguiente subfase

## 2026-03-11

### Runtime V2

#### V2.1.C — Tool Contract Normalization
- ToolExecutionResult usa ahora contrato cerrado `ToolExecutionStatus`.
- Estados soportados:
  - completed
  - failed
  - blocked
  - timed_out
  - cancelled
- El runtime deja de degradar estados a `failed`.
- ObservationInterpreter distingue:
  - SUCCESS
  - RECOVERABLE_ERROR
  - BLOCKING_ERROR

#### V2.1.D — Observability Refinement
Mejora del sistema de métricas para distinguir estados reales de ejecución de tools.

Nuevos contadores expuestos en `/metrics`:

- tools_completed
- tools_failed
- tools_blocked
- tools_timed_out

Cambios técnicos:

- Extensión de `MetricsRunResponse`
- Nueva agregación en `InMemoryStore.get_run_metrics`
- Métricas globales agregadas desde runs
- Tests de integración verificados

Impacto:

- Observabilidad real de ejecución de tools
- Separación clara entre errores recuperables y bloqueantes
- Base preparada para métricas de latencia en la siguiente subfase
