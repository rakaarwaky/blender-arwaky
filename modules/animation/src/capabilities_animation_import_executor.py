"""Animation file import and action linking capability executor (FR-Animation-008)."""

from __future__ import annotations

from pathlib import Path

from modules.animation.src.contract_animation_protocol import IAnimationImportLinkProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_constant import ALLOWED_IMPORTERS, MAX_PATH_LENGTH
from modules.animation.src.taxonomy_animation_vo import AnimationActionLinkVO, AnimationImportVO
from modules.animation.src.utility_animation_code_builder import (
    build_import_animation_code,
    build_link_action_code,
)
from modules.animation.src.utility_animation_validation import (
    bounded_name,
    ensure_mapping_result,
)


# ─── Block 1: Module Declaration ───
class AnimationImportExecutor(IAnimationImportLinkProtocol):
    """Execute bounded FBX/BVH animation imports and action linking."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def import_animation_file(self, source_path: str, importer: str | None = None) -> AnimationImportVO:
        raw_path = str(source_path).strip()
        if not raw_path or len(raw_path) > MAX_PATH_LENGTH:
            raise ValueError("source_path must be 1-4096 characters")
        selected = (importer or Path(raw_path).suffix.lstrip(".")).strip().lower()
        if selected not in ALLOWED_IMPORTERS:
            raise ValueError(f"importer must be fbx or bvh (got {selected!r})")
        resolved = Path(raw_path).expanduser()
        code = build_import_animation_code(str(resolved), selected)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object import result"
        )
        return AnimationImportVO(
            source_path=str(result.get("source_path", str(resolved))),
            importer=str(result.get("importer", selected)),
            imported_objects=tuple(str(name) for name in result.get("imported_objects", [])),
            action_names=tuple(str(name) for name in result.get("action_names", [])),
            warnings=tuple(str(value) for value in result.get("warnings", [])),
        )

    async def link_action_to_armature(self, armature_name: str, action_name: str) -> AnimationActionLinkVO:
        armature_name = bounded_name(armature_name, "armature_name")
        action_name = bounded_name(action_name, "action_name")
        code = build_link_action_code(armature_name, action_name)
        result = ensure_mapping_result(
            await self._code_executor.execute_blender_code(code), "Gateway returned a non-object import result"
        )
        return AnimationActionLinkVO(
            armature_name=str(result.get("armature_name", armature_name)),
            action_name=str(result.get("action_name", action_name)),
            previous_action_name=str(result["previous_action_name"]) if result.get("previous_action_name") else None,
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
