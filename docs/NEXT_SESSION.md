# AI-Developer — Next Session

Fase actual:

Runtime V2

Subfase completada:

V2.1.C — Tool Contract Normalization

---

## Próximo objetivo

V2.1.D — Observability Refinement

Objetivo:

Mejorar visibilidad de ejecución del runtime.

---

## Trabajo propuesto

1. Revisar métricas actuales

Archivos clave:

src/ai_developer/api/metrics.py  
src/ai_developer/application/metrics_query_service.py

---

2. Añadir métricas por ToolExecutionStatus

Contadores:

tools_completed  
tools_failed  
tools_blocked  
tools_timed_out

---

3. Exponer métricas en endpoints

/metrics/runs/{run_id}

/metrics/system

---

4. Añadir tests de métricas

tests/integration/test_api_metrics_system.py

---

## Criterio de éxito

Las métricas deben distinguir claramente:

completed  
failed  
blocked  
timed_out

sin ambigüedad.

---

## Resultado esperado

Mayor capacidad de diagnóstico del runtime.

Esto prepara el sistema para:

V2.2 — Runtime Decision Semantics
