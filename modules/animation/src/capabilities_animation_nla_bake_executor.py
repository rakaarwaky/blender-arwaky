"""Native Blender 5.2 NLA bake and validation capability executor (FR-Animation-006)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import INlaBakeValidationProtocol
from modules.animation.src.taxonomy_animation_constant import (
    MAX_FRAME,
    MAX_LIMIT,
    MAX_NAME_LENGTH,
    MAX_NLA_STEP,
    MIN_FRAME,
    MIN_LIMIT,
    MIN_NLA_STEP,
)
from modules.animation.src.taxonomy_animation_vo import NlaBakeVO, NlaValidationVO
from modules.animation.src.utility_animation_code_builder import (
    build_bake_nla_assembly_code,
    build_validate_nla_assembly_code,
)


# ─── Block 1: Module Declaration ───
class AnimationNlaBakeExecutor(INlaBakeValidationProtocol):
    """Execute bounded NLA assembly baking and validation."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def bake_nla_assembly(
        self,
        armature_name: str,
        frame_start: int,
        frame_end: int,
        step: int = 1,
        output_action: str = "Wave5_Baked_Action",
        clear_constraints: bool = False,
        clear_nla: bool = False,
    ) -> NlaBakeVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        frame_start = await self._bounded_frame(frame_start)
        frame_end = await self._bounded_frame(frame_end)
        output_action = await self._bounded_name(output_action, "output_action")
        step = int(step)
        if frame_end < frame_start or not MIN_NLA_STEP <= step <= MAX_NLA_STEP:
            raise ValueError("invalid NLA bake frame range or step")
        code = build_bake_nla_assembly_code(
            armature_name, frame_start, frame_end, step, output_action, clear_constraints, clear_nla
        )
        result = await self._execute(code)
        return NlaBakeVO(
            armature_name=str(result.get("armature_name", armature_name)),
            output_action=str(result.get("output_action", output_action)),
            frame_start=int(result.get("frame_start", frame_start)),
            frame_end=int(result.get("frame_end", frame_end)),
            step=int(result.get("step", step)),
            keyframe_count=int(result.get("keyframe_count", 0)),
            cleared_constraints=bool(result.get("cleared_constraints", clear_constraints)),
            cleared_nla=bool(result.get("cleared_nla", clear_nla)),
            changed=bool(result.get("changed", True)),
        )

    async def validate_nla_assembly(self, armature_name: str, limit: int = 100) -> NlaValidationVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        limit = int(limit)
        if not MIN_LIMIT <= limit <= MAX_LIMIT:
            raise ValueError("limit must be between 1 and 1000")
        code = build_validate_nla_assembly_code(armature_name, limit)
        result = await self._execute(code)
        return NlaValidationVO(
            armature_name=str(result.get("armature_name", armature_name)),
            track_count=int(result.get("track_count", 0)),
            strip_count=int(result.get("strip_count", 0)),
            frame_start=float(result["frame_start"]) if result.get("frame_start") is not None else None,
            frame_end=float(result["frame_end"]) if result.get("frame_end") is not None else None,
            approved=bool(result.get("approved", False)),
            warnings=tuple(str(value) for value in result.get("warnings", [])),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object NLA result")
        return result

    @staticmethod
    async def _bounded_name(value: str, label: str) -> str:
        name = str(value).strip()
        if not name or len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"{label} must be 1-256 characters")
        return name

    @staticmethod
    async def _bounded_frame(value: int) -> int:
        frame = int(value)
        if not MIN_FRAME <= frame <= MAX_FRAME:
            raise ValueError("frame must be between -100000 and 100000")
        return frame
