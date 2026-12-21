"""Capability: Layout workspace and screen executor (FR-Layout-006)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutWorkspaceProtocol
from .taxonomy_layout_event import WorkspaceUpdatedEvent
from .taxonomy_layout_vo import LayoutMutationVO, WorkspaceLayoutRequestVO
from .utility_layout_code_builder import (
    build_set_area_space_code,
    build_set_workspace_code,
    build_split_area_code,
)
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_layout_mutation


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutWorkspaceExecutor(ILayoutWorkspaceProtocol):
    """Capability executor for FR-Layout-006: workspace and screen areas."""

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
    async def set_workspace(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Switch active Blender workspace."""
        code = build_set_workspace_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Workspace layout")
        result = parse_layout_mutation(raw, str(request.workspace_name or ""), "Workspace updated")
        await emit_layout_event(self._event_emitter, WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    async def set_area_space(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Configure screen area editor space type."""
        code = build_set_area_space_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Area space")
        result = parse_layout_mutation(raw, str(request.space_type or ""), "Area space updated")
        await emit_layout_event(self._event_emitter, WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    async def split_area(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Split a screen area along a direction and factor."""
        code = build_split_area_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Screen area split")
        result = parse_layout_mutation(raw, str(request.area_index), "Screen area split")
        await emit_layout_event(self._event_emitter, WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutWorkspaceExecutor()"
