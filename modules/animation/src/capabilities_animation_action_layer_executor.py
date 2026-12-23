"""Animation action layer capability executor (FR-Animation-011)."""

from __future__ import annotations

from modules.animation.src.contract_animation_protocol import IAnimationActionLayerProtocol, IBlenderCodeGateway
from modules.animation.src.taxonomy_animation_vo import AnimationMutationVO
from modules.animation.src.utility_animation_code_builder import (
    build_create_action_layer_code,
    build_create_action_slot_code,
    build_move_slot_channels_code,
    build_stash_action_code,
)
from modules.animation.src.utility_animation_validation import bounded_name, ensure_mapping_result


# ─── Block 1: Module Declaration ───
class AnimationActionLayerExecutor(IAnimationActionLayerProtocol):
    """Execute bounded action layer and slot operations."""

    def __init__(self, code_executor: IBlenderCodeGateway) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_action_layer(self, action_name: str, layer_name: str) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        layer_name = bounded_name(layer_name, "layer_name")
        code = build_create_action_layer_code(action_name, layer_name)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def stash_action(self, action_name: str, new_action_name: str) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        new_action_name = bounded_name(new_action_name, "new_action_name")
        code = build_stash_action_code(action_name, new_action_name)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", new_action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def create_action_slot(self, action_name: str, slot_id: str) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        slot_id = bounded_name(slot_id, "slot_id")
        code = build_create_action_slot_code(action_name, slot_id)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    async def move_slot_channels(
        self,
        action_name: str,
        slot_id: str,
        target_action_name: str,
    ) -> AnimationMutationVO:
        action_name = bounded_name(action_name, "action_name")
        slot_id = bounded_name(slot_id, "slot_id")
        target_action_name = bounded_name(target_action_name, "target_action_name")
        code = build_move_slot_channels_code(action_name, slot_id, target_action_name)
        result = ensure_mapping_result(await self._code_executor.execute_blender_code(code))
        return AnimationMutationVO(
            object_name=result.get("object_name", target_action_name),
            data_path=result.get("data_path", ""),
            frame=int(result.get("frame", 0)),
            changed=bool(result.get("changed", True)),
        )

    # ─── Block 3: Module Helpers ───
