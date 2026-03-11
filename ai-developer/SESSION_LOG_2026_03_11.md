SESSION_LOG — 2026-03-11

Proyecto

AI-Developer

Tipo de sesión

Runtime stabilization — cierre de V2.1.C

Objetivo de la sesión

Cerrar la subfase V2.1.C Tool Contract Normalization y verificar que
la normalización no introdujera regresiones en la suite.

Trabajo realizado

1. Revisión del contrato actual de ejecución de tools

Se analizaron:

- src/ai_developer/domain/models.py
- src/ai_developer/tools/executor.py
- src/ai_developer/runtime/controller.py
- src/ai_developer/runtime/observation.py
- src/ai_developer/domain/enums.py
- src/ai_developer/persistence/repositories.py
- src/ai_developer/persistence/event_store.py

Conclusión de la revisión:

- el executor ya producía estados ricos
- los eventos conservaban bastante información
- el dominio y el runtime todavía colapsaban semántica
- blocked y timed_out no estaban normalizados de extremo a extremo

2. Implementación de V2.1.C

Se aplicó un patch para:

- introducir ToolExecutionStatus
- tipar ToolExecutionResult.status con enum cerrado
- añadir ToolCallStatus.TIMED_OUT
- normalizar el status devuelto por las tools
- mapear correctamente estados hacia ToolCallStatus
- refinar observation_from_tool_result
- añadir test unitario específico

3. Validación

Se detectó primero un problema operativo de entorno:

- el virtualenv real está en ~/fada/.venv
- el repo requiere export PYTHONPATH=src para imports locales

Una vez corregido eso, la validación quedó así:

- python -m pytest tests/unit/test_tool_contract_normalization.py -q -> OK
- python -m pytest tests/unit/test_shell_safety.py -q -> OK
- python -m pytest tests/unit/test_exec_shell_policy.py -q -> OK
- python -m pytest -q -> OK con xfail esperado

Decisiones importantes de la sesión

- el contrato de ejecución de tools debe ser cerrado y tipado
- blocked no debe degradarse a failed
- timed_out debe tener representación persistente explícita
- la observación debe distinguir entre bloqueo y error recuperable
- la suite completa es el criterio de validación final de la subfase

Estado al cerrar la sesión

V2.1.C queda cerrada.

Estado técnico:

- runtime estable
- API estable
- seguridad de tools estable
- contrato de tools normalizado
- tests verdes

Pendiente principal

Refinar observabilidad y métricas para comprobar que la semántica nueva
llega completa a los endpoints de métricas.

Próximo paso recomendado

V2.1.D — Observability Refinement

Evaluación de la sesión

Sesión buena y limpia.

Se cerró una subfase arquitectónicamente importante sin introducir regresiones,
y el runtime queda ahora en mejor posición para evolucionar hacia métricas
más expresivas y decisiones operativas más finas.
