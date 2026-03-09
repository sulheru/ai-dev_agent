# AI-DEVELOPER — NEXT SESSION

FASE ACTUAL: V2 Runtime funcional  
FECHA: 2026-03-09

## Objetivo de la siguiente sesión

Estabilizar el runtime mediante tests automáticos y mejorar la observabilidad.

La siguiente sesión se centrará en **consolidación del sistema**, no en nuevas capacidades.

## Prioridad 1 — Tests

Introducir pytest para validar el comportamiento del agente.

Tests mínimos necesarios:

tests/test_goal_interpreter.py

tests/test_runtime_orchestrator.py

tests/test_api_runs.py

tests/test_api_events.py

tests/test_api_metrics.py

Objetivo:

Congelar el comportamiento actual del runtime.

## Prioridad 2 — Observability

Añadir métricas globales:

- runs totales
- runs completados
- runs fallidos
- tiempo medio de ejecución
- número medio de steps
- número medio de tool calls

Nuevo endpoint sugerido:

GET /metrics/system

## Prioridad 3 — Seguridad

Endurecer exec_shell.

Medidas posibles:

- whitelist de comandos
- sandbox de ejecución
- timeout obligatorio
- límites de salida

## Prioridad 4 — Planner

Mejorar capacidad del planner para objetivos más complejos.

Ejemplos:

crear múltiples archivos  
modificar archivos existentes  
buscar y reemplazar código

## Objetivo final de la fase

Convertir el runtime actual en una base estable para evoluciones futuras del agente.

