"""Capability: Rigging armature executor (FR-Rigging-001)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.rigging.src.contract_rigging_protocol import (
    IRiggingArmatureProtocol,
    RiggingCodeExecutorProtocol,
    RiggingEventEmitterProtocol,
)
from modules.rigging.src.taxonomy_rigging_event import RIGGING_ARMATURE_MUTATED, RiggingDomainEvent
from modules.rigging.src.taxonomy_rigging_vo import (
    ArmatureStateVO,
    RiggingArmatureRequestVO,
    RiggingMutationVO,
)
from modules.rigging.src.utility_rigging_code_builder import (
    build_configure_edit_bone_code,
    build_create_armature_code,
    build_inspect_armature_code,
    parse_rigging_gateway_result,
)


# ─── Block 1: Module Declaration ───
class RiggingArmatureExecutor(IRiggingArmatureProtocol):
    """Execute bounded armature inspection, creation, and edit-bone operations."""

    def __init__(
        self,
        code_executor: RiggingCodeExecutorProtocol,
        event_emitter: RiggingEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def inspect_armature(self, object_name: str, limit: int = 100) -> ArmatureStateVO:
        code = build_inspect_armature_code(object_name, limit)
        result = await self._execute(str(code))
        raw_bones = result.get("bones", [])
        bones = (
            tuple(dict(item) for item in raw_bones if isinstance(item, Mapping))
            if isinstance(raw_bones, (list, tuple))
            else ()
        )
        raw_count = result.get("bone_count")
        bone_count = int(raw_count) if isinstance(raw_count, (int, float, str)) else len(bones)
        return ArmatureStateVO(
            object_name=str(result.get("object_name", object_name)),
            bone_count=bone_count,
            bones=bones,
        )

    async def create_armature(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO:
        code = build_create_armature_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "create_armature")),
            bone_name=str(result.get("bone_name")) if result.get("bone_name") else None,
            message=str(result.get("message", "")),
        )
        await self._emit_event(mutation)
        return mutation

    async def configure_edit_bone(self, request: RiggingArmatureRequestVO) -> RiggingMutationVO:
        code = build_configure_edit_bone_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", f"configure_edit_bone:{request.operation}")),
            bone_name=str(result.get("bone_name")) if result.get("bone_name") else None,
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
                    event_name=RIGGING_ARMATURE_MUTATED,
                    object_name=mutation.object_name,
                    operation=mutation.operation,
                    changed=mutation.changed,
                )
            )
