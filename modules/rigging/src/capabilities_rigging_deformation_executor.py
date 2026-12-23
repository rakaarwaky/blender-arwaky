"""Capability: Rigging deformation executor (FR-Rigging-006)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.rigging.src.contract_rigging_protocol import (
    IRiggingDeformationProtocol,
    RiggingCodeExecutorProtocol,
    RiggingEventEmitterProtocol,
)
from modules.rigging.src.taxonomy_rigging_event import RIGGING_DEFORMATION_UPDATED, RiggingDomainEvent
from modules.rigging.src.taxonomy_rigging_vo import (
    DeformationStateVO,
    RiggingDeformationRequestVO,
    RiggingMutationVO,
)
from modules.rigging.src.utility_rigging_code_builder import (
    build_bind_armature_modifier_code,
    build_get_deformation_state_code,
    parse_rigging_gateway_result,
)


# ─── Block 1: Module Declaration ───
class RiggingDeformationExecutor(IRiggingDeformationProtocol):
    """Execute bounded deformation inspection and explicit armature modifier binding."""

    def __init__(
        self,
        code_executor: RiggingCodeExecutorProtocol,
        event_emitter: RiggingEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def get_deformation_state(self, object_name: str) -> DeformationStateVO:
        code = build_get_deformation_state_code(object_name)
        result = await self._execute(str(code))
        raw_mods = result.get("armature_modifiers", [])
        raw_constraints = result.get("constraints", [])
        raw_shape_keys = result.get("shape_keys", [])
        return DeformationStateVO(
            object_name=str(result.get("object_name", object_name)),
            armature_modifiers=(
                tuple(dict(item) for item in raw_mods if isinstance(item, Mapping))
                if isinstance(raw_mods, (list, tuple))
                else ()
            ),
            constraints=(
                tuple(dict(item) for item in raw_constraints if isinstance(item, Mapping))
                if isinstance(raw_constraints, (list, tuple))
                else ()
            ),
            shape_keys=(
                tuple(dict(item) for item in raw_shape_keys if isinstance(item, Mapping))
                if isinstance(raw_shape_keys, (list, tuple))
                else ()
            ),
        )

    async def bind_armature_modifier(self, request: RiggingDeformationRequestVO) -> RiggingMutationVO:
        code = build_bind_armature_modifier_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "bind_armature_modifier")),
            modifier_name=str(result.get("modifier_name")) if result.get("modifier_name") else None,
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
                    event_name=RIGGING_DEFORMATION_UPDATED,
                    object_name=mutation.object_name,
                    operation=mutation.operation,
                    changed=mutation.changed,
                )
            )
