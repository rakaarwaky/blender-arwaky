"""Native Blender 5.2 NLA layer and mask capability executor (FR-Animation-005)."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import INlaLayerMaskProtocol
from modules.animation.src.taxonomy_animation_constant import (
    ALLOWED_NLA_BLEND_TYPES,
    FORBIDDEN_MASK_BONE_PREFIXES,
    MAX_LIMIT,
    MAX_NAME_LENGTH,
    MAX_NLA_INFLUENCE,
    MIN_NLA_INFLUENCE,
)
from modules.animation.src.taxonomy_animation_vo import NlaLayerVO, NlaMaskVO
from modules.animation.src.utility_animation_code_builder import (
    build_set_animation_layer_code,
    build_set_animation_mask_code,
)


# ─── Block 1: Module Declaration ───
class AnimationNlaLayerExecutor(INlaLayerMaskProtocol):
    """Execute bounded NLA layer blending and bone mask configuration."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_animation_layer(
        self,
        armature_name: str,
        track_name: str,
        blend_type: str | None = None,
        influence: float | None = None,
        is_solo: bool | None = None,
        is_muted: bool | None = None,
    ) -> NlaLayerVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        if all(value is None for value in (blend_type, influence, is_solo, is_muted)):
            raise ValueError("at least one NLA layer property must be provided")
        if blend_type is not None and blend_type not in ALLOWED_NLA_BLEND_TYPES:
            raise ValueError("unsupported NLA blend_type")
        if influence is not None:
            influence = float(influence)
            if not MIN_NLA_INFLUENCE <= influence <= MAX_NLA_INFLUENCE:
                raise ValueError(f"influence must be between {MIN_NLA_INFLUENCE} and {MAX_NLA_INFLUENCE}")
        assignments = []
        if is_solo is not None:
            assignments.append(f"track.is_solo = {bool(is_solo)}")
        if is_muted is not None:
            assignments.append(f"track.mute = {bool(is_muted)}")
        if blend_type is not None:
            assignments.append(f"strip.blend_type = {json.dumps(blend_type)}")
        if influence is not None:
            assignments.append(f"strip.influence = {influence}")
        code = build_set_animation_layer_code(
            armature_name, track_name, assignments, blend_type, influence, is_solo, is_muted
        )
        result = await self._execute(code)
        return NlaLayerVO(
            armature_name=str(result.get("armature_name", armature_name)),
            track_name=str(result.get("track_name", track_name)),
            blend_type=str(result["blend_type"]) if result.get("blend_type") else None,
            influence=float(result["influence"]) if result.get("influence") is not None else None,
            is_solo=bool(result["is_solo"]) if result.get("is_solo") is not None else None,
            is_muted=bool(result["is_muted"]) if result.get("is_muted") is not None else None,
            changed=bool(result.get("changed", True)),
        )

    async def set_animation_mask(
        self, armature_name: str, track_name: str, strip_name: str, bone_names: list[str]
    ) -> NlaMaskVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        strip_name = await self._bounded_name(strip_name, "strip_name")
        if not isinstance(bone_names, list) or len(bone_names) > MAX_LIMIT:
            raise ValueError("bone_names must be a list of no more than 1000 items")
        normalized = [await self._bounded_name(name, "bone_name") for name in bone_names]
        if any(name.startswith(FORBIDDEN_MASK_BONE_PREFIXES) for name in normalized):
            raise ValueError("animation masks may only contain Rigify animator controls")
        code = build_set_animation_mask_code(armature_name, track_name, strip_name, normalized)
        result = await self._execute(code)
        return NlaMaskVO(
            armature_name=str(result.get("armature_name", armature_name)),
            track_name=str(result.get("track_name", track_name)),
            strip_name=str(result.get("strip_name", strip_name)),
            bone_names=tuple(str(name) for name in result.get("bone_names", normalized)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object NLA result")
        return result

    @staticmethod
    async def _bounded_name(value: str, label: str) -> str:
        name = str(value).strip()
        if not name or len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"{label} must be 1-256 characters")
        return name
