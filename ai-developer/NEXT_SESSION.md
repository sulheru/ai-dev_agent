PROYECTO: AI-Developer
FASE ACTUAL: V2.1 — Runtime Stabilization
SUBFASE COMPLETADA: V2.1.C — Tool Contract Normalization
PRÓXIMA SUBFASE PROPUESTA: V2.1.D — Observability Refinement

FECHA DE CONTINUIDAD: 2026-03-11

---

CONTEXTO DEL PROYECTO

AI-Developer es un runtime para un agente autónomo capaz de ejecutar tareas de desarrollo dentro de un workspace sandbox.

Arquitectura simplificada:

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
EventStore
↓
Metrics

El sistema está construido con:

• FastAPI
• EventStore persistente
• Runtime por runs
• Workspace sandbox
• Tool system
• Observabilidad de ejecución

---

ESTADO ACTUAL DEL SISTEMA

El runtime V2 funciona correctamente.

Endpoints disponibles:

POST /runs
GET /runs/{run_id}
GET /runs/{run_id}/events
GET /metrics/runs/{run_id}
GET /metrics/system

El sistema ejecuta runs, genera eventos y expone métricas.

---

TOOLS DISPONIBLES

list_directory
read_file
write_file
search_text
exec_shell

---

SUBFASES YA CERRADAS

V2.1.B — Tool Safety

Implementado:

• shlex.split
• shell=False
• allowlist de comandos
• bloqueo de operadores peligrosos
• restricción de cwd al workspace
• timeout obligatorio
• truncado de stdout/stderr

V2.1.C — Tool Contract Normalization

Implementado:

• ToolExecutionStatus como enum de dominio
• ToolExecutionResult.status normalizado
• ToolCallStatus.TIMED_OUT
• mapeo explícito entre resultado de tool y estado persistido
• mejor semántica de observación para blocked / timed_out / failed

---

VALIDACIÓN ACTUAL

Comandos ejecutados:

python -m pytest tests/unit/test_tool_contract_normalization.py -q
python -m pytest tests/unit/test_shell_safety.py -q
python -m pytest tests/unit/test_exec_shell_policy.py -q
python -m pytest -q

Resultado:

.....  test_tool_contract_normalization.py
.....  test_shell_safety.py
...... test_exec_shell_policy.py
....x..................... suite global

Todos los tests pasan.
El xfail del RuntimeController sigue siendo esperado.

---

OBJETIVO DE LA PRÓXIMA SESIÓN

Iniciar:

V2.1.D — Observability Refinement

Queremos verificar si la semántica de estados de tools ya normalizada
se refleja correctamente en métricas y consultas.

---

TAREAS PROPUESTAS

1. Revisar agregación de métricas por tool status

Archivos probables:

- src/ai_developer/persistence/repositories.py
- src/ai_developer/persistence/event_store.py
- endpoints / servicios de métricas

Objetivo:

confirmar que completed, failed, blocked y timed_out
no se colapsan en una categoría genérica.

---

2. Revisar los endpoints de métricas

Archivos probables:

- src/ai_developer/api/...
- servicios de métricas

Objetivo:

confirmar que /metrics/runs/{run_id} y /metrics/system
reflejan correctamente los estados de tool_calls.

---

3. Añadir tests de integración de observabilidad

Objetivo:

cubrir escenarios donde una tool termine en:

- blocked
- timed_out
- failed
- completed

y comprobar su presencia en:

- events
- métricas por run
- métricas del sistema

---

CRITERIO DE ÉXITO

• métricas distinguen blocked de failed
• métricas distinguen timed_out de failed
• endpoints de métricas reflejan la normalización semántica
• existen tests de integración para esta capa

---

PRIMER PASO

Analizar el flujo completo de métricas y observar si ToolCallStatus
ya se preserva correctamente desde persistencia hasta API.
