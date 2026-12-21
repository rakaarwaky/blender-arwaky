"""Capability: Layout scene inspection executor (FR-Layout-001)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutInspectionProtocol
from .taxonomy_layout_event import SceneInspectedEvent
from .taxonomy_layout_vo import ObjectInfoVO, SceneInspectionRequestVO, SceneInspectionVO
from .utility_layout_code_builder import build_object_info_code, build_scene_info_code
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_object_info, parse_scene_inspection


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutInspectionExecutor(ILayoutInspectionProtocol):
    """Capability executor for FR-Layout-001: scene and object inspection."""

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
    async def get_scene_info(self, request: SceneInspectionRequestVO) -> SceneInspectionVO:
        """Inspect scene metadata, collections, and bounded object list."""
        code = build_scene_info_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Scene inspection")
        result = parse_scene_inspection(raw)
        await emit_layout_event(
            self._event_emitter,
            SceneInspectedEvent(scene_name=result.scene_name, object_count=result.total_object_count),
        )
        return result

    async def get_object_info(self, request: SceneInspectionRequestVO) -> ObjectInfoVO:
        """Inspect transform, world matrix, parent, and collections of an object."""
        code = build_object_info_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Object inspection")
        result = parse_object_info(raw, str(request.object_name or ""))
        await emit_layout_event(
            self._event_emitter,
            SceneInspectedEvent(scene_name=result.name, object_count=1),
        )
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutInspectionExecutor()"
