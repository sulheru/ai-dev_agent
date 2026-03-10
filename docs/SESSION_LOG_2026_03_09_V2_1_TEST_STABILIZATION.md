PROYECTO: AI-Developer
FECHA: 2026-03-09
FASE: V2.1 — Runtime Stabilization

---------------------------------------------------------------------

RESUMEN DE LA SESIÓN

Esta sesión se centró en estabilizar el runtime mediante tests y
correcciones de contrato en la API.

Se creó la primera red mínima de seguridad para el sistema.

---------------------------------------------------------------------

TRABAJO REALIZADO

1. GoalInterpreter

Se implementaron tests unitarios:

tests/unit/test_goal_interpreter.py

Cobertura:

- clasificación de objetivos
- prioridad semántica
- parsing de artefactos

Bug descubierto y corregido:

"Validar el archivo README.md"
clasificaba como:

create_file

Ahora clasifica correctamente como:

validate_artifact

Se corrigió el orden de evaluación en:

_classify_goal_type()

---------------------------------------------------------------------

2. Runtime Context Contract

Se descubrió que GoalInterpreter requiere un objeto context con:

workspace_root

Los tests ahora usan un contexto mínimo compatible.

---------------------------------------------------------------------

3. API Tests

Se estabilizaron los siguientes endpoints:

POST /runs
GET /runs/{run_id}
GET /runs/{run_id}/events
GET /metrics/runs/{run_id}
GET /metrics/system

Tests cubiertos:

tests/integration/test_api_runs.py
tests/integration/test_api_events.py
tests/integration/test_api_metrics.py
tests/integration/test_api_metrics_system.py

---------------------------------------------------------------------

4. App Canonical Entry Point

Se detectó que existían dos aplicaciones FastAPI:

src/ai_developer/api/main.py
app/main.py

Los tests ahora utilizan:

app.main

como entrypoint canónico.

---------------------------------------------------------------------

5. Observabilidad

Se mejoró el endpoint:

GET /metrics/runs/{run_id}

Ahora incluye también:

run_status

Además se introdujo el endpoint:

GET /metrics/system

para métricas globales del sistema.

---------------------------------------------------------------------

ESTADO DE LOS TESTS

Resultado final:

pytest -q

....x.....

Todo verde excepto:

RuntimeController integration test

que sigue marcado como xfail.

Esto es esperado porque el controller todavía no expone
una fachada pública estable.

---------------------------------------------------------------------

ESTADO GENERAL DEL SISTEMA

El runtime V2 sigue funcionando correctamente.

Ahora dispone de:

• tests unitarios
• tests de API
• observabilidad básica
• contratos de endpoint definidos

Esto convierte V2 en una base estable para continuar.

---------------------------------------------------------------------

SIGUIENTE PRIORIDAD TÉCNICA

V2.1.B — Tool Safety

Objetivos:

• endurecer exec_shell
• introducir allowlist de comandos
• limitar stdout/stderr
• introducir timeout obligatorio
• añadir tests de policy

Tests previstos:

tests/unit/test_exec_shell_policy.py
tests/unit/test_policy_gate.py

---------------------------------------------------------------------

FIN DE SESIÓN
