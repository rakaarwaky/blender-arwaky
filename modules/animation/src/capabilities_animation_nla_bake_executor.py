"""Native Blender 5.2 NLA bake and validation capability executor (FR-Animation-006)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IBlenderCodeGateway, INlaBakeValidationProtocol
from modules.animation.src.taxonomy_animation_constant import (
    DEFAULT_BAKED_ACTION_NAME,
    MAX_NLA_STEP,
    MIN_NLA_STEP,
)
from modules.animation.src.taxonomy_animation_vo import NlaBakeVO, NlaValidationVO
from modules.animation.src.utility_animation_code_builder import (
    build_bake_nla_assembly_code,
    build_validate_nla_assembly_code,
)
from modules.animation.src.utility_animation_validation import (
    bounded_frame,
    bounded_limit,
    bounded_name,
    ensure_mapping_result,
)


# ─── Block 1: Module Declaration ───
class AnimationNlaBakeExecutor(INlaBakeValidationProtocol):
    """Execute bounded NLA assembly baking and validation."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def bake_nla_assembly(
        self,
        armature_name: str,
        frame_start: int,
        frame_end: int,
        step: int = 1,
        output_action: str = DEFAULT_BAKED_ACTION_NAME,
        clear_constraints: bool = False,
        clear_nla: bool = False,
    ) -> NlaBakeVO:
        armature_name = bounded_name(armature_name, "armature_name")
        frame_start = bounded_frame(frame_start)
        frame_end = bounded_frame(frame_end)
        output_action = bounded_name(output_action, "output_action")
        step = int(step)
        if frame_end < frame_start or not MIN_NLA_STEP <= step <= MAX_NLA_STEP:
            raise ValueError("invalid NLA bake frame range or step")
        code = build_bake_nla_assembly_code(
            armature_name, frame_start, frame_end, step, output_action, clear_constraints, clear_nla
        )
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object NLA result"
        )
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
        armature_name = bounded_name(armature_name, "armature_name")
        limit = bounded_limit(limit)
        code = build_validate_nla_assembly_code(armature_name, limit)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object NLA result"
        )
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
