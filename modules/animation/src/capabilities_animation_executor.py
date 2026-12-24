"""Animation state inspection capability executor (FR-Animation-001)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.animation.src.contract_animation_protocol import IAnimationStateProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import (
    DEFAULT_FRAME_CURRENT,
    DEFAULT_FRAME_END,
    DEFAULT_FRAME_START,
)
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
from modules.animation.src.utility_animation_validation import (
    bounded_limit,
    bounded_name,
    ensure_mapping_result,
)


# ─── Block 1: Module Declaration ───
class AnimationExecutor(IAnimationStateProtocol):
    """Execute bounded animation state and action listing queries."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def get_state(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        limit = bounded_limit(limit)
        code = build_get_state_code(str(object_name), limit)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return self._state_from_mapping(result)

    async def list_keyframes(self, object_name: str, limit: int = 100) -> AnimationStateVO:
        """List bounded keyframes for an object.

        Implemented as an alias of `get_state`: both return the bounded
        `AnimationStateVO` (curves with at most `limit` curves and `limit`
        keyframe points each).
        """
        return await self.get_state(object_name, limit)

    async def list_actions(self, armature_name: str | None = None, limit: int = 100) -> tuple[AnimationActionVO, ...]:
        limit = bounded_limit(limit)
        name = bounded_name(armature_name, "armature_name") if armature_name is not None else None
        code = build_list_actions_code(name, limit)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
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
    @staticmethod
    def _state_from_mapping(result: Mapping[str, Any]) -> AnimationStateVO:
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
            frame_start=int(result.get("frame_start", DEFAULT_FRAME_START)),
            frame_end=int(result.get("frame_end", DEFAULT_FRAME_END)),
            current_frame=int(result.get("current_frame", DEFAULT_FRAME_CURRENT)),
            curves=tuple(curves),
        )
