"""Capability: Layout 3D viewport navigation executor (FR-Layout-007)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutViewportProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import ViewportUpdatedEvent
from .taxonomy_layout_vo import LayoutMutationVO, ViewportNavigationRequestVO
from .utility_layout_code_builder import (
    build_frame_viewport_code,
    build_set_viewport_shading_code,
    build_set_viewport_view_code,
)
from .utility_layout_result_parser import parse_layout_mutation

logger = logging.getLogger(__name__)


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
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, "VIEW_3D", "Viewport shading updated")
        await self._emit(ViewportUpdatedEvent(shading_mode=str(request.shading_mode or "")))
        return result

    async def frame_viewport(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Frame selected object or all objects in 3D viewport."""
        code = build_frame_viewport_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, str(request.frame_target or "SCENE"), "Viewport framed")
        await self._emit(ViewportUpdatedEvent(shading_mode=""))
        return result

    async def set_viewport_view(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Set 3D viewport perspective, view location, and view distance."""
        code = build_set_viewport_view_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, "VIEW_3D", "Viewport view updated")
        await self._emit(ViewportUpdatedEvent(shading_mode=""))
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
            logger.exception("Layout viewport gateway failure")
            raise LayoutExecutionError(f"Viewport operation failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutViewportExecutor()"
