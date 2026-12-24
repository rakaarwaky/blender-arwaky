"""Capability: Rigging pose executor (FR-Rigging-003)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.rigging.src.contract_rigging_protocol import (
    IRiggingPoseProtocol,
    RiggingCodeExecutorProtocol,
    RiggingEventEmitterProtocol,
)
from modules.rigging.src.taxonomy_rigging_event import RIGGING_POSE_UPDATED, RiggingDomainEvent
from modules.rigging.src.taxonomy_rigging_vo import (
    RiggingMutationVO,
    RiggingPoseRequestVO,
)
from modules.rigging.src.utility_rigging_code_builder import (
    build_apply_pose_library_code,
    build_reset_pose_code,
    build_set_pose_bone_transform_code,
    parse_rigging_gateway_result,
)


# ─── Block 1: Module Declaration ───
class RiggingPoseExecutor(IRiggingPoseProtocol):
    """Execute bounded pose-bone transform, reset, and pose-library operations."""

    def __init__(
        self,
        code_executor: RiggingCodeExecutorProtocol,
        event_emitter: RiggingEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def set_pose_bone_transform(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        code = build_set_pose_bone_transform_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "set_pose_bone_transform")),
            bone_name=str(result.get("bone_name")) if result.get("bone_name") else None,
            message=str(result.get("message", "")),
        )
        await self._emit_event(mutation)
        return mutation

    async def reset_pose(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        code = build_reset_pose_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "reset_pose")),
            bone_name=str(result.get("bone_name")) if result.get("bone_name") else None,
            message=str(result.get("message", "")),
        )
        await self._emit_event(mutation)
        return mutation

    async def apply_pose_library(self, request: RiggingPoseRequestVO) -> RiggingMutationVO:
        code = build_apply_pose_library_code(request)
        result = await self._execute(str(code))
        mutation = RiggingMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "apply_pose_library")),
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
                    event_name=RIGGING_POSE_UPDATED,
                    object_name=mutation.object_name,
                    operation=mutation.operation,
                    changed=mutation.changed,
                )
            )
