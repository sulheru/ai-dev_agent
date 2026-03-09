# AI-Developer — CHANGELOG

## 2026-03-09 — V1 Vertical Slice

Primera implementación funcional del núcleo del sistema AI-Developer.

### Arquitectura implementada

Se ha construido el primer vertical slice ejecutable del sistema, demostrando el ciclo completo del agente:

goal → session → run → plan → step → tool_call → observation → validation → run_completed

### Componentes implementados

#### Dominio

Entidades principales:

- Session
- Run
- Step
- Plan
- ToolCall
- Observation
- Event
- ConversationMessage

Enums principales:

- SessionStatus
- RunStatus
- StepStatus
- ToolCallStatus
- ObservationType
- StepType
- MessageRole
- MessageType

---

#### Persistencia

Implementación SQLite con repositorios para:

- SessionRepository
- RunRepository
- StepRepository
- PlanRepository
- ToolCallRepository
- ObservationRepository
- MessageRepository

Sistema de eventos:

- EventStore
- tabla `events`

Todos los eventos del runtime quedan registrados.

---

#### Tools V1

Implementadas tools reales sobre filesystem:

- list_directory
- write_file
- read_file
- search_text
- exec_shell

Todas ejecutadas mediante:

ToolExecutor

---

#### Runtime

Implementado `RuntimeController` con flujo:

1. crear sesión
2. registrar mensaje de usuario
3. crear run
4. construir contexto
5. generar plan
6. ejecutar steps
7. ejecutar tool calls
8. registrar observaciones
9. validar resultado
10. cerrar run

---

#### Planner

Planner inicial simple basado en objetivo.

Plan generado:

1. listar directorio
2. verificar README
3. crear README si falta
4. validar README
5. registrar observaciones
6. finalizar run

---

#### API

API mínima con FastAPI.

Endpoints disponibles:

POST /sessions  
POST /runs  
GET /runs/{run_id}  
GET /runs/{run_id}/events  

---

#### Validación final

El runtime ahora incluye:

- verificación de existencia de README
- creación automática si no existe
- validación posterior mediante read_file
- observación de tipo validation_success

---

### Resultado

La V1 demuestra que el agente puede:

- recibir un objetivo
- preparar el entorno
- ejecutar herramientas reales
- observar resultados
- validar el resultado
- registrar todo el proceso
- finalizar con resumen

Esto constituye el **primer vertical slice funcional del sistema AI-Developer**.
