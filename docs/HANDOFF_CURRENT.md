# AI-Developer — Handoff Actual

## Estado del proyecto

Runtime V2 estable.

Arquitectura funcional:

Goal
↓
GoalInterpreter
↓
Planner
↓
RuntimeController
↓
Tool Execution
↓
EventEmitter
↓
EventStore
↓
Metrics

Sistema probado mediante tests unitarios e integración.

## Estado actual del runtime

Tools disponibles:

- list_directory
- read_file
- write_file
- search_text
- exec_shell

Endpoints activos:

POST /runs  
GET /runs/{run_id}  
GET /runs/{run_id}/events  
GET /metrics/runs/{run_id}  
GET /metrics/system  

Tests pasando:

- unit tests
- runtime tests
- metrics API tests

## Observabilidad actual

Las métricas ahora distinguen estados reales de tool execution:

tools_completed  
tools_failed  
tools_blocked  
tools_timed_out  

Los errores agregados se calculan como:

errors_total =
    tools_failed +
    tools_blocked +
    tools_timed_out

Esto elimina la ambigüedad anterior donde todo se agrupaba como `errors_total`.

## Estado de arquitectura

Separación clara de capas:

API  
Application Query Services  
State Store  
Runtime  
Tools  

La agregación de métricas ocurre en:

app/state/memory_store.py

y se expone vía:

app/application/metrics_query_service.py

## Deuda técnica pendiente

- `cancelled` aún no se expone en métricas
- métricas de latencia de tools no implementadas
- schema API de métricas aún usa `dict` en algunos endpoints
- EventStore sigue siendo in-memory

## Estabilidad del runtime

Alta.

Todos los tests pasan.

Runtime listo para evolucionar observabilidad.
