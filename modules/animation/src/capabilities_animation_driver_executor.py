"""Animation driver capability executor (FR-Animation-009)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationDriverProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import (
    build_add_driver_code,
    build_copy_driver_code,
    build_remove_driver_code,
)
from modules.animation.src.utility_animation_validation import ensure_mapping_result


# ─── Block 1: Module Declaration ───
class AnimationDriverExecutor(IAnimationDriverProtocol):
    """Execute bounded driver add/copy/remove operations."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def add_driver(
        self,
        object_name: str,
        data_path: str,
        driver_variable: str,
        target_object: str = "",
        target_property: str = "",
    ) -> AnimationMutationVO:
        code = build_add_driver_code(
            object_name,
            data_path,
            driver_variable,
            target_object,
            target_property,
        )
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", object_name)),
            data_path=str(result.get("data_path", data_path)),
            changed=bool(result.get("changed", True)),
        )

    async def copy_driver(self, object_name: str, source_data_path: str, target_data_path: str) -> AnimationMutationVO:
        code = build_copy_driver_code(object_name, source_data_path, target_data_path)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", object_name)),
            data_path=str(result.get("data_path", target_data_path)),
            changed=bool(result.get("changed", True)),
        )

    async def remove_driver(self, object_name: str, data_path: str) -> AnimationMutationVO:
        code = build_remove_driver_code(object_name, data_path)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", object_name)),
            data_path=str(result.get("data_path", data_path)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
