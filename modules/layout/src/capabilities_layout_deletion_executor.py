"""Capability: Layout object deletion executor (FR-Layout-004)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutDeletionProtocol
from .taxonomy_layout_event import ObjectDeletedEvent
from .taxonomy_layout_vo import LayoutMutationVO, ObjectDeletionRequestVO
from .utility_layout_code_builder import build_delete_object_code
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_layout_mutation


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
        """Delete an object from the scene with protected-type guard."""
        code = build_delete_object_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Object deletion")
        result = parse_layout_mutation(raw, request.object_name, "Object deleted")
        await emit_layout_event(self._event_emitter, ObjectDeletedEvent(target_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutDeletionExecutor()"
