"""Animation keying set capability executor (FR-Animation-010)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationKeyingSetProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import (
    build_add_keying_set_path_code,
    build_create_keying_set_code,
    build_export_keying_set_code,
    build_remove_keying_set_code,
)
from modules.animation.src.utility_animation_validation import ensure_mapping_result


# ─── Block 1: Module Declaration ───
class AnimationKeyingSetExecutor(IAnimationKeyingSetProtocol):
    """Execute bounded keying set operations."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_keying_set(self, armature_name: str, keying_set_name: str) -> AnimationMutationVO:
        code = build_create_keying_set_code(armature_name, keying_set_name)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", armature_name)),
            data_path=str(result.get("data_path", "keying_sets")),
            changed=bool(result.get("changed", True)),
        )

    async def add_keying_set_path(
        self,
        armature_name: str,
        keying_set_name: str,
        path: str,
    ) -> AnimationMutationVO:
        code = build_add_keying_set_path_code(armature_name, keying_set_name, path)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", armature_name)),
            data_path=str(result.get("data_path", path)),
            changed=bool(result.get("changed", True)),
        )

    async def remove_keying_set(self, armature_name: str, keying_set_name: str) -> AnimationMutationVO:
        code = build_remove_keying_set_code(armature_name, keying_set_name)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", armature_name)),
            data_path=str(result.get("data_path", keying_set_name)),
            changed=bool(result.get("changed", True)),
        )

    async def export_keying_set(
        self,
        armature_name: str,
        keying_set_name: str,
        export_path: str,
    ) -> AnimationMutationVO:
        code = build_export_keying_set_code(armature_name, keying_set_name, export_path)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("object_name", armature_name)),
            data_path=str(result.get("data_path", export_path)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
