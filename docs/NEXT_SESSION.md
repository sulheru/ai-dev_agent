# AI-Developer — Próxima Sesión

## Fase actual

Runtime V2

Subfase completada:

V2.1.E — Tool Latency Metrics

## Próxima subfase sugerida

V2.1.F — Metrics by Tool Name

## Objetivo

Añadir desglose de métricas por nombre de tool.

El runtime ya sabe:

- cuántas tools se ejecutan
- cuántas fallan
- cuántas se bloquean
- cuánto tardan en promedio

La siguiente mejora es saber eso por herramienta concreta.

## Métricas objetivo

Por tool:

- calls_total
- completed_total
- failed_total
- blocked_total
- timed_out_total
- avg_duration_ms
- max_duration_ms
- min_duration_ms

Ejemplo conceptual:

{
  "read_file": {
    "calls_total": 12,
    "completed_total": 12,
    "failed_total": 0,
    "avg_duration_ms": 8,
    "max_duration_ms": 15,
    "min_duration_ms": 3
  },
  "write_file": {
    "calls_total": 4,
    "completed_total": 3,
    "failed_total": 1,
    "avg_duration_ms": 19,
    "max_duration_ms": 44,
    "min_duration_ms": 7
  }
}

## Cambios técnicos esperados

1. Confirmar el campo estable de nombre de tool en payload de eventos terminales

Eventos relevantes:
- tool_call_completed
- tool_call_failed
- tool_call_blocked
- tool_call_timeout

2. Extender agregación en:

app/state/memory_store.py

3. Exponer desglose por tool en:

app/application/metrics_query_service.py
app/api/metrics.py

4. Decidir forma de exposición:

Opción A:
- añadir campo `tools_breakdown` en `/metrics/system`
- añadir campo `tools_breakdown` en `/metrics/runs/{run_id}`

Opción B:
- crear endpoint nuevo:
  - `GET /metrics/runs/{run_id}/tools`
  - `GET /metrics/system/tools`

## Criterio de éxito

El runtime debe poder responder:

- qué tool falla más
- qué tool se bloquea más
- qué tool tarda más
- qué tool concentra más uso

## Nota de continuidad

La subfase anterior ya quedó cerrada y verificada:

V2.1.E — Tool Latency Metrics

No reabrir esa parte salvo regresión.
