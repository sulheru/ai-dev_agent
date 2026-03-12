# AI-Developer — Changelog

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
