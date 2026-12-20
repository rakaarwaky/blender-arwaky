"""Animation pose asset capability executor (FR-Animation-007)."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationPoseAssetProtocol
from modules.animation.src.taxonomy_animation_constant import (
    MAX_BLEND_FACTOR,
    MAX_CATALOG_PATH_LENGTH,
    MAX_LIMIT,
    MAX_NAME_LENGTH,
    MIN_BLEND_FACTOR,
    MIN_LIMIT,
)
from modules.animation.src.taxonomy_animation_vo import AnimationPoseAssetStateVO, AnimationPoseAssetVO


# ─── Block 1: Module Declaration ───
class AnimationPoseExecutor(IAnimationPoseAssetProtocol):
    """Execute bounded pose asset listing, creation, application, and blending."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def list_pose_assets(self, limit: int = 100) -> tuple[AnimationPoseAssetVO, ...]:
        limit = int(limit)
        if not MIN_LIMIT <= limit <= MAX_LIMIT:
            raise ValueError("limit must be between 1 and 1000")
        code = """
import bpy
items = []
for action in list(bpy.data.actions)[:__LIMIT__]:
    if action.asset_data is None:
        continue
    items.append({"name": action.name, "is_pose_asset": True,
                  "frame_start": float(action.frame_range[0]),
                  "frame_end": float(action.frame_range[1]),
                  "catalog_id": getattr(action.asset_data, "catalog_id", None)})
result = {"assets": items}
""".replace("__LIMIT__", str(limit))
        result = await self._execute(code)
        return tuple(
            AnimationPoseAssetVO(
                name=str(item.get("name", "")),
                is_pose_asset=bool(item.get("is_pose_asset", False)),
                frame_start=float(item.get("frame_start", 0.0)),
                frame_end=float(item.get("frame_end", 0.0)),
                catalog_id=str(item["catalog_id"]) if item.get("catalog_id") else None,
            )
            for item in result.get("assets", [])
            if isinstance(item, Mapping)
        )

    async def create_pose_asset(
        self, armature_name: str, pose_name: str, catalog_path: str | None = None
    ) -> AnimationPoseAssetVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        pose_name = await self._bounded_name(pose_name, "pose_name")
        catalog_path = "" if catalog_path is None else str(catalog_path).strip()
        if len(catalog_path) > MAX_CATALOG_PATH_LENGTH:
            raise ValueError("catalog_path must not exceed 1024 characters")
        code = (
            """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
for candidate in list(bpy.context.selected_objects):
    candidate.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
if obj.mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
bpy.ops.poselib.create_pose_asset(pose_name=__POSE_NAME__, catalog_path=__CATALOG_PATH__)
action = bpy.data.actions.get(__POSE_NAME__)
if action is None:
    action = obj.animation_data.action if obj.animation_data else None
if action is None:
    raise RuntimeError("Pose asset creation did not produce an Action")
result = {"name": action.name, "is_pose_asset": action.asset_data is not None,
          "frame_start": float(action.frame_range[0]), "frame_end": float(action.frame_range[1]),
          "catalog_id": getattr(action.asset_data, "catalog_id", None)}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
            .replace("__POSE_NAME__", json.dumps(pose_name))
            .replace("__CATALOG_PATH__", json.dumps(catalog_path))
        )
        result = await self._execute(code)
        return AnimationPoseAssetVO(
            name=str(result.get("name", pose_name)),
            is_pose_asset=bool(result.get("is_pose_asset", False)),
            frame_start=float(result.get("frame_start", 0.0)),
            frame_end=float(result.get("frame_end", 0.0)),
            catalog_id=str(result["catalog_id"]) if result.get("catalog_id") else None,
        )

    async def apply_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float = 1.0, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._apply_pose_asset(armature_name, asset_name, blend_factor, flipped, False)

    async def blend_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._apply_pose_asset(armature_name, asset_name, blend_factor, flipped, True)

    # ─── Block 3: Module Helpers ───
    async def _apply_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float, flipped: bool, blended: bool
    ) -> AnimationPoseAssetStateVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        asset_name = await self._bounded_name(asset_name, "asset_name")
        factor = float(blend_factor)
        if not MIN_BLEND_FACTOR <= factor <= MAX_BLEND_FACTOR:
            raise ValueError("blend_factor must be between 0.0 and 1.0")
        operator = "bpy.ops.poselib.blend_pose_asset" if blended else "bpy.ops.poselib.apply_pose_asset"
        code = (
            """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
asset = bpy.data.actions.get(__ASSET_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
if asset is None or asset.asset_data is None:
    raise ValueError("Pose asset not found: " + __ASSET_NAME__)
for candidate in list(bpy.context.selected_objects):
    candidate.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
if obj.mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
__OPERATOR__(asset_library_type="LOCAL", relative_asset_identifier=asset.name,
             blend_factor=__BLEND_FACTOR__, flipped=__FLIPPED__)
result = {"armature_name": obj.name, "asset_name": asset.name,
          "blend_factor": __BLEND_FACTOR__, "flipped": __FLIPPED__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
            .replace("__ASSET_NAME__", json.dumps(asset_name))
            .replace("__OPERATOR__", operator)
            .replace("__BLEND_FACTOR__", str(factor))
            .replace("__FLIPPED__", "True" if flipped else "False")
        )
        result = await self._execute(code)
        return AnimationPoseAssetStateVO(
            armature_name=str(result.get("armature_name", armature_name)),
            asset_name=str(result.get("asset_name", asset_name)),
            blend_factor=float(result.get("blend_factor", factor)),
            flipped=bool(result.get("flipped", flipped)),
            changed=bool(result.get("changed", True)),
        )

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
