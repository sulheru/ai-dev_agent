from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError

from app.schemas import RuntimeContext, SelectedToolCallPlan, ToolExecutionResult
from app.tools.registry import ToolRegistry


class ToolExecutor:
    def __init__(self, registry: ToolRegistry) -> None:
        self.registry = registry

    def execute(
        self,
        tool_plan: SelectedToolCallPlan,
        context: RuntimeContext,
    ) -> ToolExecutionResult:
        spec = self.registry.get_spec(tool_plan.tool_name)
        impl = self.registry.get_impl(tool_plan.tool_name)

        started = time.time()

        try:
            payload = dict(tool_plan.payload)
            result_payload = self._run_with_timeout(
                impl=impl,
                payload=payload,
                timeout_seconds=spec.timeout_seconds,
                workspace_root=context.workspace_root,
            )
            finished = time.time()

            return ToolExecutionResult(
                tool_name=tool_plan.tool_name,
                status="success",
                started_at=self._ts(started),
                finished_at=self._ts(finished),
                duration_ms=int((finished - started) * 1000),
                payload=result_payload,
                policy_decision="allowed",
            )
        except FuturesTimeoutError:
            finished = time.time()
            return ToolExecutionResult(
                tool_name=tool_plan.tool_name,
                status="timeout",
                started_at=self._ts(started),
                finished_at=self._ts(finished),
                duration_ms=int((finished - started) * 1000),
                payload={},
                error_code="timeout",
                error_message=f"Tool execution exceeded timeout for {tool_plan.tool_name}",
                policy_decision="allowed",
            )
        except Exception as exc:
            finished = time.time()
            return ToolExecutionResult(
                tool_name=tool_plan.tool_name,
                status="error",
                started_at=self._ts(started),
                finished_at=self._ts(finished),
                duration_ms=int((finished - started) * 1000),
                payload={},
                error_code=exc.__class__.__name__,
                error_message=str(exc),
                policy_decision="allowed",
            )

    def _run_with_timeout(
        self,
        impl: object,
        payload: dict,
        timeout_seconds: int,
        workspace_root: str,
    ) -> dict:
        def _invoke() -> dict:
            import os

            previous_cwd = os.getcwd()
            try:
                os.chdir(workspace_root)
                return impl.execute(payload)
            finally:
                os.chdir(previous_cwd)

        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_invoke)
            return future.result(timeout=timeout_seconds)

    @staticmethod
    def _ts(epoch_seconds: float):
        from datetime import datetime, UTC

        return datetime.fromtimestamp(epoch_seconds, tz=UTC)
