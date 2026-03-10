PROYECTO: AI-Developer
FECHA: 2026-03-10
FASE: V2.1 — Runtime Stabilization
SUBFASE: V2.1.B — Tool Safety

---

RESUMEN DE LA SESIÓN

Durante esta sesión se implementó el endurecimiento de seguridad de la herramienta `exec_shell`.

Objetivo: impedir que el agente ejecute comandos arbitrarios que puedan comprometer el host.

Se introdujo un sistema de validación previa de comandos y restricciones de ejecución dentro del workspace.

---

CAMBIOS PRINCIPALES

Nuevo módulo:

src/ai_developer/tools/shell_safety.py

Responsabilidades:

• parsing seguro de comandos (shlex.split)
• allowlist de ejecutables permitidos
• bloqueo de operadores peligrosos
• validación de timeout
• restricción de cwd al workspace
• truncado de salida stdout/stderr

---

MODIFICACIONES

src/ai_developer/tools/builtin/exec_shell.py

Cambios:

• eliminación de shell=True
• ejecución con subprocess.run(shell=False)
• validación previa mediante shell_safety
• soporte de cwd
• soporte de timeout configurable
• truncado de output
• manejo estructurado de timeout

---

src/ai_developer/tools/executor.py

Cambios:

• introducción de estado "blocked"
• manejo explícito de ShellPolicyError

Esto permite distinguir entre:

completed
failed
blocked
timed_out

---

TESTS IMPLEMENTADOS

tests/unit/test_shell_safety.py
tests/unit/test_exec_shell_policy.py

Cobertura:

• comandos permitidos
• comandos bloqueados
• operadores de shell prohibidos
• escapes de workspace
• timeout
• truncado de output

---

RESULTADO DE TEST SUITE

python -m pytest -q

Resultado:

....x................

Todos los tests pasan.

El xfail corresponde al RuntimeController y es esperado.

---

ESTADO DEL SISTEMA

Runtime: estable
API: estable
Tools: endurecidas
Observabilidad: funcional

La superficie de ataque del host ha sido reducida significativamente.

---

PRÓXIMA FASE SUGERIDA

V2.1.C — Tool Contract Normalization

Objetivos posibles:

• formalizar estados de ejecución de tools
• reflejar "blocked" y "timed_out" en métricas
• mejorar observabilidad de errores de tool
• preparar runtime para ejecución más compleja

---

FIN DE SESIÓN
