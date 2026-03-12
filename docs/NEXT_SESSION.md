# AI-Developer — Próxima Sesión

## Fase actual

Runtime V2

Subfase completada:

V2.1.D — Observability Refinement

## Próxima subfase

V2.1.E — Tool Latency Metrics

## Objetivo

Añadir métricas de latencia de ejecución de tools.

El runtime debe ser capaz de medir cuánto tarda cada tool.

## Métricas a introducir

Por run:

tool_avg_duration_ms  
tool_max_duration_ms  
tool_min_duration_ms  

Por sistema:

tool_avg_duration_ms  
tool_max_duration_ms  

## Cambios técnicos esperados

1. Registrar duración de tool execution

Probablemente en:

runtime/event_emitter.py  
o  
tools/executor.py

2. Extender eventos de tool execution

Payload esperado:

{
  "tool": "read_file",
  "duration_ms": 23,
  "status": "completed"
}

3. Extender agregación en:

app/state/memory_store.py

4. Extender schema:

MetricsRunResponse

## Resultado esperado

El endpoint:

GET /metrics/runs/{run_id}

deberá devolver también:

tool_avg_duration_ms  
tool_max_duration_ms  
tool_min_duration_ms  

Esto permitirá detectar degradaciones de rendimiento del runtime.

## Criterio de éxito

El runtime debe poder responder:

- qué tools fallan
- qué tools se bloquean
- qué tools tardan demasiado

con métricas claras.
