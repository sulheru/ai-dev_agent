# AI-DEVELOPER — CHANGELOG

## 2026-03-09

### V1 → V2 Runtime Evolution

Se ha completado la transición desde el primer vertical slice del agente hacia una arquitectura de runtime más estructurada.

### Runtime

Se introducen nuevos componentes del runtime:

- GoalInterpreter
- Planner
- StepSelector
- ToolSelector
- PolicyGate
- ToolExecutor
- ObservationInterpreter
- RunEvaluator

El runtime ahora ejecuta un **loop de agente estructurado**.

Flujo operativo:

goal
→ interpret_goal
→ plan
→ select_step
→ select_tool
→ policy_check
→ tool_execution
→ observation
→ evaluate
→ finish / replan

### Observabilidad

Se amplía el sistema de eventos.

Eventos añadidos:

- goal_interpreted
- plan_created
- step_selected
- tool_selected
- policy_check_passed
- tool_call_started
- tool_call_completed
- observation_recorded
- validation_success
- run_completed
- run_failed

Esto permite reconstruir completamente el comportamiento del agente.

### API

Se verifican endpoints:

POST /sessions  
POST /runs  
GET /runs/{run_id}/events  
GET /metrics/runs/{run_id}

La API permite inspeccionar ejecuciones completas.

### Workspace Execution

El agente ahora puede:

- inspeccionar el workspace
- decidir rutas
- crear artefactos
- validar artefactos

Ejemplo validado:

Goal:

Crear README.md en el workspace y validarlo

Resultado:

runs/api_demo/README.md generado correctamente.

### Correcciones realizadas

Se corrigió el clasificador de objetivos:

Problema inicial:

La presencia de "workspace" en el goal provocaba clasificación incorrecta como:

inspect_repo

Solución:

Reordenar prioridad del GoalInterpreter:

modify_file  
create_file  
search_code  
validate_artifact  
inspect_repo

También se normalizó el artefacto:

README.md

### Resultado

El runtime ahora completa runs correctamente sin replans innecesarios.

Estado actual del sistema:

V2 — Runtime funcional con planificación dinámica.

