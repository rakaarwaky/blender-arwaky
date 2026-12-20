"""Capability: Layout object deletion executor (FR-Layout-004)."""

from __future__ import annotations

import inspect
import logging

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.shared.src.taxonomy_core_vo import PythonCode

from .contract_layout_protocol import ILayoutDeletionProtocol
from .taxonomy_layout_error import LayoutExecutionError
from .taxonomy_layout_event import ObjectDeletedEvent
from .taxonomy_layout_vo import LayoutMutationVO, ObjectDeletionRequestVO
from .utility_layout_code_builder import build_delete_object_code
from .utility_layout_result_parser import parse_layout_mutation

logger = logging.getLogger(__name__)


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutDeletionExecutor(ILayoutDeletionProtocol):
    """Capability executor for FR-Layout-004: object deletion."""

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
    async def delete_object(self, request: ObjectDeletionRequestVO) -> LayoutMutationVO:
        """Safely delete an object and optionally purge orphan data."""
        code = build_delete_object_code(request)
        raw = await self._execute_code(code)
        result = parse_layout_mutation(raw, request.object_name, "Object deleted")
        await self._emit(ObjectDeletedEvent(target_name=result.target_name))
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
            logger.exception("Layout deletion gateway failure")
            raise LayoutExecutionError(f"Object deletion failed: {exc}") from exc

    async def _emit(self, event: object) -> None:
        if self._event_emitter is not None and hasattr(self._event_emitter, "emit"):
            try:
                res = self._event_emitter.emit(event)
                if inspect.isawaitable(res):
                    await res
            except Exception:
                logger.warning("Failed to emit %s", type(event).__name__)

    def __repr__(self) -> str:
        return "LayoutDeletionExecutor()"
