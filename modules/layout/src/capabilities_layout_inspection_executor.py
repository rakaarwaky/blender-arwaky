"""Capability: Layout scene and object inspection executor (FR-Layout-001)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutInspectionProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import SceneInspectedEvent
from .taxonomy_layout_vo import ObjectInfoVO, SceneInspectionRequestVO, SceneInspectionVO
from .utility_layout_code_builder import build_object_info_code, build_scene_info_code
from .utility_layout_result_parser import parse_object_info, parse_scene_inspection

logger = logging.getLogger(__name__)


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
        """Inspect active scene hierarchy and bounded object inventory."""
        code = build_scene_info_code(request)
        raw = await self._execute_code(code)
        result = parse_scene_inspection(raw)
        await self._emit(SceneInspectedEvent(scene_name=result.scene_name, object_count=result.total_object_count))
        return result

    async def get_object_info(self, request: SceneInspectionRequestVO) -> ObjectInfoVO:
        """Inspect individual object metadata."""
        code = build_object_info_code(request)
        raw = await self._execute_code(code)
        result = parse_object_info(raw, str(request.object_name or ""))
        await self._emit(SceneInspectedEvent(scene_name=result.name, object_count=1))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _execute_code(self, code: PythonCode) -> object:
        try:
            outcome = self._code_executor.execute_blender_code(code)
            if inspect.isawaitable(outcome):
                return await outcome
            return outcome
        except ValueError:
            raise
        except RuntimeError:
            raise
        except Exception as exc:
            logger.exception("Layout inspection gateway failure")
            raise LayoutExecutionError(f"Layout inspection failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutInspectionExecutor()"
