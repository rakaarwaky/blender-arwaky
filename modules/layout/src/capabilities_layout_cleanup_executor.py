"""Capability: Layout scene cleanup executor (FR-Layout-005)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutCleanupProtocol
from .taxonomy_layout_event import SceneCleanedEvent
from .taxonomy_layout_vo import SceneCleanupRequestVO, SceneCleanupVO
from .utility_layout_code_builder import build_cleanup_scene_code
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_scene_cleanup


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutCleanupExecutor(ILayoutCleanupProtocol):
    """Capability executor for FR-Layout-005: policy-driven scene cleanup."""

    def __init__(
        self,
        code_executor: ICodeExecutionProtocol,
        event_emitter: object | None = None,
    ) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def cleanup_scene(self, request: SceneCleanupRequestVO) -> SceneCleanupVO:
        """Execute dry-run or destructive cleanup within the requested scope."""
        code = build_cleanup_scene_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Scene cleanup")
        result = parse_scene_cleanup(raw, request.scope, request.dry_run)
        await emit_layout_event(
            self._event_emitter,
            SceneCleanedEvent(scope=result.scope, removed_count=result.removed_count),
        )
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutCleanupExecutor()"
