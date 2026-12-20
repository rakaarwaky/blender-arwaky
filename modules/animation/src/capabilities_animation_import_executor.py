"""Animation import and action linking capability executor (FR-Animation-008)."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import IAnimationImportLinkProtocol
from modules.animation.src.taxonomy_animation_constant import ALLOWED_IMPORTERS, MAX_NAME_LENGTH, MAX_PATH_LENGTH
from modules.animation.src.taxonomy_animation_vo import AnimationActionLinkVO, AnimationImportVO


# ─── Block 1: Module Declaration ───
class AnimationImportExecutor(IAnimationImportLinkProtocol):
    """Execute bounded FBX/BVH animation imports and action-to-armature linking."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def import_animation_file(self, source_path: str, importer: str | None = None) -> AnimationImportVO:
        path = str(source_path).strip()
        if not path or len(path) > MAX_PATH_LENGTH:
            raise ValueError("source_path must be 1-4096 characters")
        suffix = path.rsplit(".", 1)[-1].lower() if "." in path else ""
        selected_importer = str(importer or suffix).lower()
        if selected_importer not in ALLOWED_IMPORTERS:
            raise ValueError("importer must be fbx or bvh")
        operator = "bpy.ops.import_scene.fbx" if selected_importer == "fbx" else "bpy.ops.import_anim.bvh"
        code = (
            """
import bpy
before_objects = set(bpy.data.objects.keys())
before_actions = set(bpy.data.actions.keys())
__OPERATOR__(filepath=__SOURCE_PATH__)
after_objects = [name for name in bpy.data.objects.keys() if name not in before_objects]
after_actions = [name for name in bpy.data.actions.keys() if name not in before_actions]
result = {"source_path": __SOURCE_PATH__, "importer": __IMPORTER__,
          "imported_objects": after_objects, "action_names": after_actions, "warnings": []}
""".replace("__OPERATOR__", operator)
            .replace("__SOURCE_PATH__", json.dumps(path))
            .replace("__IMPORTER__", json.dumps(selected_importer))
        )
        result = await self._execute(code)
        return AnimationImportVO(
            source_path=str(result.get("source_path", path)),
            importer=str(result.get("importer", selected_importer)),
            imported_objects=tuple(str(item) for item in result.get("imported_objects", [])),
            action_names=tuple(str(item) for item in result.get("action_names", [])),
            warnings=tuple(str(item) for item in result.get("warnings", [])),
        )

    async def link_action_to_armature(self, armature_name: str, action_name: str) -> AnimationActionLinkVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        action_name = await self._bounded_name(action_name, "action_name")
        code = """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError(f"Armature object not found: {__ARMATURE_NAME__}")
action = bpy.data.actions.get(__ACTION_NAME__)
if action is None:
    raise ValueError(f"Action not found: {__ACTION_NAME__}")
obj.animation_data_create()
previous = obj.animation_data.action.name if obj.animation_data.action else None
changed = previous != action.name
obj.animation_data.action = action
result = {"armature_name": obj.name, "action_name": action.name,
          "previous_action_name": previous, "changed": changed}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name)).replace("__ACTION_NAME__", json.dumps(action_name))
        result = await self._execute(code)
        return AnimationActionLinkVO(
            armature_name=str(result.get("armature_name", armature_name)),
            action_name=str(result.get("action_name", action_name)),
            previous_action_name=str(result["previous_action_name"]) if result.get("previous_action_name") else None,
            changed=bool(result.get("changed", False)),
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
