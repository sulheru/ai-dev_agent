CHANGELOG

2026-03-11 — V2.1.C Tool Contract Normalization

Estado general

Se cierra la subfase V2.1.C dentro de V2.1 Runtime Stabilization.

El runtime ya no trata el resultado de ejecución de tools como un estado binario implícito.
Se formaliza el contrato de ToolExecutionResult y se normaliza la semántica de estados
entre dominio, executor, controller y observation layer.

Subfase previa ya cerrada

V2.1.B — Tool Safety

Resultado de V2.1.C

- ToolExecutionResult deja de depender de un status libre sin contrato cerrado.
- Se introduce ToolExecutionStatus como enum de dominio.
- Se añade TIMED_OUT al modelo de ToolCallStatus.
- blocked deja de degradarse a failed en tool_calls.
- timed_out pasa a tener representación formal explícita.
- observation_from_tool_result deja de colapsar todos los errores en una sola semántica.
- La suite completa sigue estable.

Cambios implementados

Dominio

- src/ai_developer/domain/enums.py
  - añadido ToolExecutionStatus
  - añadido ToolCallStatus.TIMED_OUT

- src/ai_developer/domain/models.py
  - ToolExecutionResult.status pasa a usar ToolExecutionStatus

Ejecución de tools

- src/ai_developer/tools/executor.py
  - normalización explícita del status devuelto por la tool
  - preservación estructurada de completed / failed / blocked / timed_out

Runtime

- src/ai_developer/runtime/controller.py
  - mapeo explícito desde ToolExecutionStatus hacia ToolCallStatus
  - separación semántica entre failed, blocked y timed_out
  - mejora del tratamiento de observaciones de error

Observación

- src/ai_developer/runtime/observation.py
  - completed -> SUCCESS
  - blocked -> BLOCKING_ERROR
  - timed_out -> RECOVERABLE_ERROR
  - failed -> RECOVERABLE_ERROR

Tests añadidos

- tests/unit/test_tool_contract_normalization.py

Validación ejecutada

- python -m pytest tests/unit/test_tool_contract_normalization.py -q
- python -m pytest tests/unit/test_shell_safety.py -q
- python -m pytest tests/unit/test_exec_shell_policy.py -q
- python -m pytest -q

Resultado

- tests nuevos: OK
- tests de seguridad: OK
- suite completa: OK
- xfail esperado del RuntimeController: se mantiene

Estado al cierre

Runtime estable.
API estable.
Seguridad de tools estable.
Contrato de ejecución de tools normalizado.

Siguiente fase recomendada

V2.1.D — Observability Refinement

Foco propuesto:

- exponer métricas separadas por tool status
- distinguir claramente completed / failed / blocked / timed_out
- revisar /metrics/runs/{run_id}
- revisar /metrics/system
- evitar pérdida semántica en agregaciones
