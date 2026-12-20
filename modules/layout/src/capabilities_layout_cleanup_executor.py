"""Capability: Layout scene cleanup executor (FR-Layout-005)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutCleanupProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import SceneCleanedEvent
from .taxonomy_layout_vo import SceneCleanupRequestVO, SceneCleanupVO
from .utility_layout_code_builder import build_cleanup_scene_code
from .utility_layout_result_parser import parse_scene_cleanup

logger = logging.getLogger(__name__)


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
        """Execute policy-driven bulk cleanup or dry-run preview."""
        code = build_cleanup_scene_code(request)
        raw = await self._execute_code(code)
        result = parse_scene_cleanup(raw, request.scope, request.dry_run)
        await self._emit(
            SceneCleanedEvent(
                scope=result.scope,
                removed_count=result.removed_count,
                dry_run=result.dry_run,
            )
        )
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
            logger.exception("Layout cleanup gateway failure")
            raise LayoutExecutionError(f"Scene cleanup failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutCleanupExecutor()"
