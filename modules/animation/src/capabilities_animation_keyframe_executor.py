"""Animation keyframe insertion capability executor (FR-Animation-002)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationKeyframeProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import (
    ALLOWED_OBJECT_KEYFRAME_PATHS,
    ALLOWED_POSE_BONE_PATHS,
    MAX_SHAPE_KEY_VALUE,
    MAX_VECTOR_INDEX,
    MIN_INDEX,
    MIN_SHAPE_KEY_VALUE,
    VECTOR_KEYFRAME_PATHS,
)
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO, ShapeKeyKeyframeVO
from modules.animation.src.utility_animation_code_builder import (
    build_insert_keyframe_code,
    build_insert_pose_bone_keyframe_code,
    build_shape_key_keyframe_code,
)
from modules.animation.src.utility_animation_validation import (
    bounded_float,
    bounded_frame,
    bounded_name,
    ensure_mapping_result,
)


# ─── Block 1: Module Declaration ───
class AnimationKeyframeExecutor(IAnimationKeyframeProtocol):
    """Execute bounded object, pose bone, and shape key keyframe insertions."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def insert_keyframe(
        self, object_name: str, frame: int, data_path: str, index: int | None = None
    ) -> AnimationMutationVO:
        path = str(data_path)
        if path not in ALLOWED_OBJECT_KEYFRAME_PATHS:
            raise ValueError(f"Unsupported animation data path: {path}")
        frame = bounded_frame(frame)
        bounded_index = None if index is None else self._bounded_index(index, path)
        code = build_insert_keyframe_code(str(object_name), frame, path, bounded_index)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result["object_name"]),
            data_path=str(result["data_path"]),
            frame=int(result["frame"]),
            changed=bool(result.get("changed", True)),
        )

    async def insert_pose_bone_keyframe(
        self,
        armature_name: str,
        bone_name: str,
        frame: int,
        data_path: str,
        index: int | None = None,
    ) -> AnimationMutationVO:
        armature_name = bounded_name(armature_name, "armature_name")
        bone_name = bounded_name(bone_name, "bone_name")
        frame = bounded_frame(frame)
        path = str(data_path)
        if path not in ALLOWED_POSE_BONE_PATHS:
            raise ValueError(f"Unsupported pose bone animation data path: {path}")
        bounded_index = None if index is None else self._bounded_index(index, path)
        code = build_insert_pose_bone_keyframe_code(armature_name, bone_name, frame, path, bounded_index)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=str(result.get("armature_name", armature_name)),
            data_path=f"pose_bones[{result.get('bone_name', bone_name)!r}].{path}",
            frame=int(result.get("frame", frame)),
            changed=bool(result.get("changed", True)),
        )

    async def set_shape_key_keyframe(
        self, mesh_name: str, shape_key_name: str, value: float, frame: int
    ) -> ShapeKeyKeyframeVO:
        mesh_name = bounded_name(mesh_name, "mesh_name")
        shape_key_name = bounded_name(shape_key_name, "shape_key_name")
        value = bounded_float(value, "value", MIN_SHAPE_KEY_VALUE, MAX_SHAPE_KEY_VALUE)
        frame = bounded_frame(frame)
        code = build_shape_key_keyframe_code(mesh_name, shape_key_name, value, frame)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return ShapeKeyKeyframeVO(
            mesh_name=str(result.get("mesh_name", mesh_name)),
            shape_key_name=str(result.get("shape_key_name", shape_key_name)),
            value=float(result.get("value", value)),
            frame=int(result.get("frame", frame)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
    @staticmethod
    def _bounded_index(value: int, data_path: str) -> int:
        """Validate an F-curve array index.

        Vector-valued data paths (location, rotation_quaternion, scale,
        visibility) accept index 0..255 per FR-Animation-002; other channels
        are limited to index 0..3.
        """
        index = int(value)
        maximum = MAX_VECTOR_INDEX if data_path in VECTOR_KEYFRAME_PATHS else 3
        if not MIN_INDEX <= index <= maximum:
            raise ValueError(f"index must be between {MIN_INDEX} and {maximum} for data path {data_path!r}")
        return index
