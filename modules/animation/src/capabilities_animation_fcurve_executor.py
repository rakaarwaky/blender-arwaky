"""Animation F-curve editing capability executor (FR-Animation-012)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationFCurveEditProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import (
    ALLOWED_FCURVE_EASINGS,
    ALLOWED_FCURVE_INTERPOLATIONS,
    MAX_FCURVE_FACTOR,
    MAX_FCURVE_ITERATIONS,
    MIN_FCURVE_FACTOR,
    MIN_FCURVE_ITERATIONS,
)
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import (
    build_convert_samples_code,
    build_decimate_fcurves_code,
    build_set_curve_easing_code,
    build_set_curve_interpolation_code,
    build_smooth_fcurves_code,
)
from modules.animation.src.utility_animation_validation import bounded_float, bounded_name, ensure_mapping_result


# ─── Block 1: Module Declaration ───
class AnimationFCurveExecutor(IAnimationFCurveEditProtocol):
    """Execute bounded F-curve editing operations."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def smooth_curves(
        self,
        action_name: str,
        curve_names: list[str],
        factor: float = 0.5,
        iterations: int = 1,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        factor = bounded_float(factor, "factor", MIN_FCURVE_FACTOR, MAX_FCURVE_FACTOR)
        iterations = int(iterations)
        if not MIN_FCURVE_ITERATIONS <= iterations <= MAX_FCURVE_ITERATIONS:
            raise ValueError(f"iterations must be between {MIN_FCURVE_ITERATIONS} and {MAX_FCURVE_ITERATIONS}")
        code = build_smooth_fcurves_code(action_name, curve_names, factor, iterations)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def decimate_curves(
        self,
        action_name: str,
        curve_names: list[str],
        factor: float = 0.5,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        factor = bounded_float(factor, "factor", MIN_FCURVE_FACTOR, MAX_FCURVE_FACTOR)
        code = build_decimate_fcurves_code(action_name, curve_names, factor)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def set_curve_easing(
        self,
        action_name: str,
        curve_names: list[str],
        easing_type: str,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        if easing_type not in ALLOWED_FCURVE_EASINGS:
            raise ValueError(f"unsupported F-curve easing type: {easing_type!r}")
        code = build_set_curve_easing_code(action_name, curve_names, easing_type)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def set_curve_interpolation(
        self,
        action_name: str,
        curve_names: list[str],
        interpolation_type: str,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        if interpolation_type not in ALLOWED_FCURVE_INTERPOLATIONS:
            raise ValueError(f"unsupported F-curve interpolation type: {interpolation_type!r}")
        code = build_set_curve_interpolation_code(action_name, curve_names, interpolation_type)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def convert_samples(
        self,
        action_name: str,
        curve_names: list[str],
        to_samples: bool = True,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        code = build_convert_samples_code(action_name, curve_names, to_samples)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
