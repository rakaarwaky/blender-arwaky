"""Animation keyframe insertion capability executor (FR-Animation-002)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationKeyframeProtocol
from modules.animation.src.taxonomy_animation_constant import (
    ALLOWED_OBJECT_KEYFRAME_PATHS,
    ALLOWED_POSE_BONE_PATHS,
    MAX_FRAME,
    MAX_INDEX,
    MAX_NAME_LENGTH,
    MAX_SHAPE_KEY_VALUE,
    MIN_FRAME,
    MIN_INDEX,
    MIN_SHAPE_KEY_VALUE,
)
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO, ShapeKeyKeyframeVO
from modules.animation.src.utility_animation_code_builder import (
    build_insert_keyframe_code,
    build_insert_pose_bone_keyframe_code,
    build_shape_key_keyframe_code,
)


# ─── Block 1: Module Declaration ───
class AnimationKeyframeExecutor(IAnimationKeyframeProtocol):
    """Execute bounded object, pose bone, and shape key keyframe insertions."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def insert_keyframe(
        self, object_name: str, frame: int, data_path: str, index: int | None = None
    ) -> AnimationMutationVO:
        path = str(data_path)
        if path not in ALLOWED_OBJECT_KEYFRAME_PATHS:
            raise ValueError(f"Unsupported animation data path: {path}")
        frame = await self._bounded_frame(frame)
        bounded_index = None if index is None else await self._bounded_index(index)
        code = build_insert_keyframe_code(str(object_name), frame, path, bounded_index)
        result = await self._execute(code)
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
        armature_name = await self._bounded_name(armature_name, "armature_name")
        bone_name = await self._bounded_name(bone_name, "bone_name")
        frame = await self._bounded_frame(frame)
        path = str(data_path)
        if path not in ALLOWED_POSE_BONE_PATHS:
            raise ValueError(f"Unsupported pose bone animation data path: {path}")
        bounded_index = None if index is None else await self._bounded_index(index)
        code = build_insert_pose_bone_keyframe_code(armature_name, bone_name, frame, path, bounded_index)
        result = await self._execute(code)
        return AnimationMutationVO(
            object_name=str(result.get("armature_name", armature_name)),
            data_path=f"pose_bones[{result.get('bone_name', bone_name)!r}].{path}",
            frame=int(result.get("frame", frame)),
            changed=bool(result.get("changed", True)),
        )

    async def set_shape_key_keyframe(
        self, mesh_name: str, shape_key_name: str, value: float, frame: int
    ) -> ShapeKeyKeyframeVO:
        mesh_name = await self._bounded_name(mesh_name, "mesh_name")
        shape_key_name = await self._bounded_name(shape_key_name, "shape_key_name")
        value = float(value)
        if not MIN_SHAPE_KEY_VALUE <= value <= MAX_SHAPE_KEY_VALUE:
            raise ValueError("value must be between 0.0 and 1.0")
        frame = await self._bounded_frame(frame)
        code = build_shape_key_keyframe_code(mesh_name, shape_key_name, value, frame)
        result = await self._execute(code)
        return ShapeKeyKeyframeVO(
            mesh_name=str(result.get("mesh_name", mesh_name)),
            shape_key_name=str(result.get("shape_key_name", shape_key_name)),
            value=float(result.get("value", value)),
            frame=int(result.get("frame", frame)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object animation result")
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

    @staticmethod
    async def _bounded_index(value: int) -> int:
        index = int(value)
        if not MIN_INDEX <= index <= MAX_INDEX:
            raise ValueError("index must be between 0 and 3")
        return index
