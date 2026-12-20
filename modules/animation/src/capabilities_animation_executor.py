"""Animation state inspection capability executor (FR-Animation-001)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationStateProtocol
from modules.animation.src.taxonomy_animation_constant import MAX_LIMIT, MIN_LIMIT
from modules.animation.src.taxonomy_animation_vo import (
    AnimationActionVO,
    AnimationCurveVO,
    AnimationKeyframeVO,
    AnimationStateVO,
)
from modules.animation.src.utility_animation_code_builder import (
    build_get_state_code,
    build_list_actions_code,
)


# ─── Block 1: Module Declaration ───
class AnimationExecutor(IAnimationStateProtocol):
    """Execute bounded animation state and action listing queries."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def get_state(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        limit = await self._bounded_limit(limit)
        code = build_get_state_code(str(object_name), limit)
        result = await self._execute(code)
        return await self._state_from_mapping(result)

    async def list_keyframes(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        return await self.get_state(object_name, limit)

    async def list_actions(self, armature_name: str | None = None, limit: int = 100) -> tuple[AnimationActionVO, ...]:
        limit = await self._bounded_limit(limit)
        code = build_list_actions_code(str(armature_name) if armature_name else None, limit)
        result = await self._execute(code)
        return tuple(
            AnimationActionVO(
                name=str(item.get("name", "")),
                frame_start=float(item.get("frame_start", 0.0)),
                frame_end=float(item.get("frame_end", 0.0)),
                curve_count=int(item.get("curve_count", 0)),
                slot_count=int(item.get("slot_count", 0)),
            )
            for item in result.get("actions", [])
            if isinstance(item, Mapping)
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object animation result")
        return result

    @staticmethod
    async def _bounded_limit(value: int) -> int:
        limit = int(value)
        if not MIN_LIMIT <= limit <= MAX_LIMIT:
            raise ValueError("limit must be between 1 and 1000")
        return limit

    @staticmethod
    async def _state_from_mapping(result: Mapping[str, object]) -> AnimationStateVO:
        curves = []
        for raw_curve in result.get("curves", []):
            if not isinstance(raw_curve, Mapping):
                continue
            points = tuple(
                AnimationKeyframeVO(
                    frame=float(point.get("frame", 0.0)),
                    value=float(point.get("value", 0.0)),
                    index=int(point.get("index", raw_curve.get("array_index", 0))),
                )
                for point in raw_curve.get("keyframes", [])
                if isinstance(point, Mapping)
            )
            curves.append(
                AnimationCurveVO(
                    data_path=str(raw_curve.get("data_path", "")),
                    array_index=int(raw_curve.get("array_index", 0)),
                    keyframes=points,
                )
            )
        return AnimationStateVO(
            object_name=str(result.get("object_name", "")),
            action_name=str(result["action_name"]) if result.get("action_name") else None,
            frame_start=int(result.get("frame_start", 1)),
            frame_end=int(result.get("frame_end", 250)),
            current_frame=int(result.get("current_frame", 1)),
            curves=tuple(curves),
        )
