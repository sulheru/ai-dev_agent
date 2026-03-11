# AI-Developer — Changelog

## 2026-03-10 — V2.1.C Tool Contract Normalization

Se completa la subfase **V2.1.C** del Runtime V2.

### Objetivo

Normalizar el contrato de ejecución de tools y evitar ambigüedades entre:

- errores técnicos
- bloqueos de policy
- timeouts

### Cambios principales

#### Dominio

Se introduce el enum:

ToolExecutionStatus

Estados soportados:

- completed
- failed
- blocked
- timed_out
- cancelled

ToolExecutionResult ahora usa un **contrato cerrado** en lugar de `str`.

#### Runtime

RuntimeController ahora mapea correctamente:

ToolExecutionStatus → ToolCallStatus

completed → completed  
blocked → blocked  
timed_out → timed_out  
failed → failed

El runtime ya no degrada estados a `failed`.

#### Observability

La interpretación de resultados de tools ahora distingue:

completed → SUCCESS  
blocked → BLOCKING_ERROR  
timed_out → RECOVERABLE_ERROR  
failed → RECOVERABLE_ERROR

#### Executor

ToolExecutor normaliza el estado devuelto por tools.

Se preservan correctamente:

blocked  
failed  
timed_out

#### Persistencia

EventStore ya guardaba el payload completo, por lo que **no fue necesario modificar la capa de persistencia**.

### Tests añadidos

tests/unit/test_tool_contract_normalization.py

Cobertura:

- contrato cerrado de ToolExecutionResult
- soporte de timed_out
- mapping correcto de observaciones

### Resultado

Suite completa de tests en verde.

V2.1.C se considera **cerrada**.
