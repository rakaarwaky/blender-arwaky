"""Capability: Layout 3D viewport navigation executor (FR-Layout-007)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutViewportProtocol
from .taxonomy_layout_event import ViewportUpdatedEvent
from .taxonomy_layout_vo import LayoutMutationVO, ViewportNavigationRequestVO
from .utility_layout_code_builder import (
    build_frame_viewport_code,
    build_set_viewport_shading_code,
    build_set_viewport_view_code,
)
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_layout_mutation


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutViewportExecutor(ILayoutViewportProtocol):
    """Capability executor for FR-Layout-007: 3D viewport navigation."""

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
    async def set_viewport_shading(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Set 3D viewport shading mode."""
        code = build_set_viewport_shading_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Viewport shading")
        result = parse_layout_mutation(raw, "VIEW_3D", "Viewport shading updated")
        await emit_layout_event(self._event_emitter, ViewportUpdatedEvent(shading_mode=str(request.shading_mode or "")))
        return result

    async def frame_viewport(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Frame selected object or all objects in 3D viewport."""
        code = build_frame_viewport_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Viewport framing")
        result = parse_layout_mutation(raw, str(request.frame_target or "SCENE"), "Viewport framed")
        await emit_layout_event(self._event_emitter, ViewportUpdatedEvent(shading_mode=""))
        return result

    async def set_viewport_view(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Set 3D viewport perspective, view location, and view distance."""
        code = build_set_viewport_view_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Viewport view")
        result = parse_layout_mutation(raw, "VIEW_3D", "Viewport view updated")
        await emit_layout_event(self._event_emitter, ViewportUpdatedEvent(shading_mode=""))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutViewportExecutor()"
