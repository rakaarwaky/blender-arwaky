"""Capability: Rigging shape key executor (FR-Rigging-005)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.rigging.src.contract_rigging_protocol import (
    IRiggingShapeKeyProtocol,
    RiggingCodeExecutorProtocol,
    RiggingEventEmitterProtocol,
)
from modules.rigging.src.taxonomy_rigging_event import RIGGING_SHAPE_KEY_CONFIGURED, RiggingDomainEvent
from modules.rigging.src.taxonomy_rigging_vo import (
    RiggingMutationVO,
    RiggingShapeKeyRequestVO,
)
from modules.rigging.src.utility_rigging_code_builder import (
    build_configure_shape_key_code,
    parse_rigging_gateway_result,
)


# ─── Block 1: Module Declaration ───
class RiggingShapeKeyExecutor(IRiggingShapeKeyProtocol):
    """Execute bounded mesh shape key configuration operations."""

    def __init__(
        self,
        code_executor: RiggingCodeExecutorProtocol,
        event_emitter: RiggingEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_shape_key(self, request: RiggingShapeKeyRequestVO) -> RiggingMutationVO:
        code = build_configure_shape_key_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_shape_key")),
            shape_key_name=str(result.get("shape_key_name")) if result.get("shape_key_name") else None,
            message=str(result.get("message", "")),
        )
        await self._emit_event(mutation)
        return mutation

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_rigging_gateway_result(raw)

    async def _emit_event(self, mutation: RiggingMutationVO) -> None:
        if self._event_emitter is not None:
            await self._event_emitter.emit(
                RiggingDomainEvent(
                    event_name=RIGGING_SHAPE_KEY_CONFIGURED,
                    object_name=mutation.object_name,
                    operation=mutation.operation,
                    changed=mutation.changed,
                )
            )
