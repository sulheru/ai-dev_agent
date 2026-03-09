# AI-Developer — NEXT SESSION

## Objetivo

Evolucionar la V1 hacia un agente más general y robusto.

---

# Prioridades técnicas

## 1 — Mejorar API

Agregar endpoints:

GET /sessions/{session_id}

GET /sessions/{session_id}/runs

GET /runs

GET /events

---

## 2 — Robustez del runtime

Mejoras:

- normalizar payloads JSON de eventos
- manejo de errores más estructurado
- logs de ejecución
- control de timeouts en tools
- manejo de policy en ToolExecutor

---

## 3 — Planner más avanzado

Reemplazar planner estático por:

planner basado en objetivo.

Ejemplo:

Goal:
"crear un script python que liste archivos"

Planner debería producir:

1. buscar archivos python
2. leer archivos relevantes
3. generar script
4. escribir archivo
5. ejecutar script
6. validar salida

---

## 4 — Motor de selección de tools

Introducir componente:

ToolSelector

Responsable de:

- decidir qué tool usar
- generar payload
- validar seguridad

---

## 5 — Observability

Agregar:

- endpoint de métricas
- estadísticas de runs
- tiempo de ejecución
- número de steps
- número de tool calls

---

## 6 — Testing

Agregar tests automáticos:

pytest

tests para:

- runtime
- tools
- repositories
- api

---

## Objetivo de la próxima iteración

Convertir el runtime actual en un **agente capaz de resolver tareas simples de desarrollo real**.
