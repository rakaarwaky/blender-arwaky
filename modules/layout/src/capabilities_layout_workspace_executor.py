"""Capability: Layout workspace and screen executor (FR-Layout-006)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutWorkspaceProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import WorkspaceUpdatedEvent
from .taxonomy_layout_vo import LayoutMutationVO, WorkspaceLayoutRequestVO
from .utility_layout_code_builder import (
    build_set_area_space_code,
    build_set_workspace_code,
    build_split_area_code,
)
from .utility_layout_result_parser import parse_layout_mutation

logger = logging.getLogger(__name__)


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
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, str(request.workspace_name or ""), "Workspace updated")
        await self._emit(WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    async def set_area_space(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Configure screen area editor space type."""
        code = build_set_area_space_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, str(request.space_type or ""), "Area space updated")
        await self._emit(WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    async def split_area(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Split a screen area along a direction and factor."""
        code = build_split_area_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, str(request.area_index), "Screen area split")
        await self._emit(WorkspaceUpdatedEvent(workspace_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _execute_code(self, code: PythonCode) -> object:
        try:
            outcome = self._code_executor.execute_blender_code(code)
            if inspect.isawaitable(outcome):
                return await outcome
            return outcome
        except (ValueError, RuntimeError):
            raise
        except Exception as exc:
            logger.exception("Layout workspace gateway failure")
            raise LayoutExecutionError(f"Workspace layout operation failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutWorkspaceExecutor()"
