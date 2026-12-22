"""Native Blender 5.2 pose asset capability executor (FR-Animation-007)."""

from __future__ import annotations

from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationPoseAssetProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import (
    MAX_BLEND_FACTOR,
    MAX_CATALOG_PATH_LENGTH,
    MIN_BLEND_FACTOR,
)
from modules.animation.src.taxonomy_animation_vo import AnimationPoseAssetStateVO, AnimationPoseAssetVO
from modules.animation.src.utility_animation_code_builder import (
    build_apply_pose_asset_code,
    build_create_pose_asset_code,
    build_list_pose_assets_code,
)
from modules.animation.src.utility_animation_validation import (
    bounded_float,
    bounded_limit,
    bounded_name,
    ensure_mapping_result,
)


# ─── Block 1: Module Declaration ───
class AnimationPoseExecutor(IAnimationPoseAssetProtocol):
    """Execute bounded native Blender Pose Library asset actions."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def list_pose_assets(self, limit: int = 100) -> tuple[AnimationPoseAssetVO, ...]:
        limit = bounded_limit(limit)
        code = build_list_pose_assets_code(limit)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object pose result"
        )
        return tuple(
            AnimationPoseAssetVO(
                name=str(item.get("name", "")),
                is_pose_asset=bool(item.get("is_pose_asset", True)),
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
        armature_name = bounded_name(armature_name, "armature_name")
        pose_name = bounded_name(pose_name, "pose_name")
        catalog = catalog_path.strip() if catalog_path is not None else ""
        if len(catalog) > MAX_CATALOG_PATH_LENGTH:
            raise ValueError("catalog_path must be <= 1024 characters")
        code = build_create_pose_asset_code(armature_name, pose_name, catalog)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object pose result"
        )
        return AnimationPoseAssetVO(
            name=str(result.get("name", pose_name)),
            is_pose_asset=bool(result.get("is_pose_asset", True)),
            frame_start=float(result.get("frame_start", 0.0)),
            frame_end=float(result.get("frame_end", 0.0)),
            catalog_id=str(result["catalog_id"]) if result.get("catalog_id") else None,
        )

    async def apply_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float = 1.0, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._apply_or_blend_pose(armature_name, asset_name, blend_factor, flipped, blended=False)

    async def blend_pose_asset(
        self, armature_name: str, asset_name: str, blend_factor: float = 0.5, flipped: bool = False
    ) -> AnimationPoseAssetStateVO:
        return await self._apply_or_blend_pose(armature_name, asset_name, blend_factor, flipped, blended=True)

    # ─── Block 3: Module Helpers ───
    async def _apply_or_blend_pose(
        self, armature_name: str, asset_name: str, blend_factor: float, flipped: bool, blended: bool
    ) -> AnimationPoseAssetStateVO:
        armature_name = bounded_name(armature_name, "armature_name")
        asset_name = bounded_name(asset_name, "asset_name")
        factor = bounded_float(blend_factor, "blend_factor", MIN_BLEND_FACTOR, MAX_BLEND_FACTOR)
        code = build_apply_pose_asset_code(armature_name, asset_name, factor, bool(flipped), blended)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object pose result"
        )
        return AnimationPoseAssetStateVO(
            armature_name=str(result.get("armature_name", armature_name)),
            asset_name=str(result.get("asset_name", asset_name)),
            blend_factor=float(result.get("blend_factor", factor)),
            flipped=bool(result.get("flipped", flipped)),
            changed=bool(result.get("changed", True)),
        )
