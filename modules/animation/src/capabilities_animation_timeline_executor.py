"""Animation timeline configuration capability executor (FR-Animation-003)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationTimelineProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import SCENE_OBJECT_SENTINEL
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import build_set_timeline_code
from modules.animation.src.utility_animation_validation import bounded_frame, ensure_mapping_result


# ─── Block 1: Module Declaration ───
class AnimationTimelineExecutor(IAnimationTimelineProtocol):
    """Execute bounded scene timeline frame range updates."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_timeline(
        self, frame_start: int, frame_end: int, current_frame: int | None = None
    ) -> AnimationMutationVO:
        start = bounded_frame(frame_start)
        end = bounded_frame(frame_end)
        if end < start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        current = end if current_frame is None else bounded_frame(current_frame)
        if not start <= current <= end:
            raise ValueError("current_frame must be within the timeline range")
        code = build_set_timeline_code(start, end, current)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            # Scene-level mutation sentinel: `AnimationMutationVO.object_name ==
            # SCENE_OBJECT_SENTINEL` marks timeline changes (no named object).
            object_name=SCENE_OBJECT_SENTINEL,
            frame_start=int(result["frame_start"]),
            frame_end=int(result["frame_end"]),
            current_frame=int(result["current_frame"]),
        )

    # ─── Block 3: Module Helpers ───
