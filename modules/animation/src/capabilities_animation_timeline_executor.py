"""Animation timeline configuration capability executor (FR-Animation-003)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationTimelineProtocol
from modules.animation.src.taxonomy_animation_constant import MAX_FRAME, MIN_FRAME
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import build_set_timeline_code


# ─── Block 1: Module Declaration ───
class AnimationTimelineExecutor(IAnimationTimelineProtocol):
    """Execute bounded scene timeline frame range updates."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_timeline(
        self, frame_start: int, frame_end: int, current_frame: int | None = None
    ) -> AnimationMutationVO:
        start = await self._bounded_frame(frame_start)
        end = await self._bounded_frame(frame_end)
        if end < start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        current = end if current_frame is None else await self._bounded_frame(current_frame)
        if not start <= current <= end:
            raise ValueError("current_frame must be within the timeline range")
        code = build_set_timeline_code(start, end, current)
        result = await self._execute(code)
        return AnimationMutationVO(
            object_name="__scene__",
            frame_start=int(result["frame_start"]),
            frame_end=int(result["frame_end"]),
            current_frame=int(result["current_frame"]),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object animation result")
        return result

    @staticmethod
    async def _bounded_frame(value: int) -> int:
        frame = int(value)
        if not MIN_FRAME <= frame <= MAX_FRAME:
            raise ValueError("frame must be between -100000 and 100000")
        return frame
