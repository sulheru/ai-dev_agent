from __future__ import annotations

import inspect
from types import SimpleNamespace

import pytest

from tests._imports import import_first


def _get_goal_interpreter():
    return import_first(
        [
            ("app.runtime.goal_interpreter", "GoalInterpreter"),
            ("runtime.goal_interpreter", "GoalInterpreter"),
        ]
    )


def _make_context():
    """
    Contexto mínimo compatible con el contrato actual observado:
    GoalInterpreter necesita al menos .workspace_root
    """
    return SimpleNamespace(
        workspace_root="/tmp/test-workspace",
        session_id="sess_test",
        run_id="run_test",
        metadata={},
    )


def _classify(result):
    if isinstance(result, str):
        return result
    if isinstance(result, dict):
        return (
            result.get("goal_type")
            or result.get("type")
            or result.get("intent")
            or result.get("classification")
        )
    for attr in ("goal_type", "type", "intent", "classification"):
        if hasattr(result, attr):
            return getattr(result, attr)
    raise AssertionError(f"No sé interpretar el resultado del GoalInterpreter: {result!r}")


def _interpret(interpreter, text: str):
    context = _make_context()

    if hasattr(interpreter, "interpret"):
        method = interpreter.interpret
        sig = inspect.signature(method)
        params = list(sig.parameters.values())

        if len(params) == 1:
            return method(text)

        if len(params) == 2:
            return method(text, context)

        raise AssertionError(f"Firma inesperada de GoalInterpreter.interpret: {sig}")

    if hasattr(interpreter, "__call__"):
        return interpreter(text)

    raise AssertionError("GoalInterpreter no expone interpret() ni __call__()")


def test_create_readme_goal_has_priority_over_workspace_word():
    GoalInterpreter = _get_goal_interpreter()
    interpreter = GoalInterpreter()

    result = _interpret(interpreter, "Crear README.md en el workspace y validarlo")
    assert _classify(result) == "create_file"


@pytest.mark.parametrize(
    ("goal_text", "expected"),
    [
        ("Crear README.md", "create_file"),
        ("Buscar TODO en el repositorio", "search_code"),
        ("Validar el archivo README.md", "validate_artifact"),
        ("Inspeccionar el workspace", "inspect_repo"),
    ],
)
def test_goal_classification_smoke_cases(goal_text, expected):
    GoalInterpreter = _get_goal_interpreter()
    interpreter = GoalInterpreter()

    result = _interpret(interpreter, goal_text)
    assert _classify(result) == expected
