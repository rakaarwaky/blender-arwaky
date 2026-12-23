"""Capability: Texturing UDIM & render slot executor.

FR-Texturing-006: UDIM tile grids and image editor render slots.
Validates image name, UDIM tile index (1001..2000), resolution (1..16384),
and render slot index (0..32) before delegating to the gateway.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.texturing.src.contract_texturing_protocol import ITexturingUdimProtocol
from modules.texturing.src.taxonomy_texturing_constant import (
    MAX_RENDER_SLOT,
    MAX_UDIM_TILE,
    MIN_RENDER_SLOT,
    MIN_UDIM_TILE,
    VALID_RENDER_SLOT_OPS,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    TexturingMutationVO,
    UdimTileRequestVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_dims,
    bounded_int,
    bounded_name,
    parse_mutation,
)


class TexturingUdimExecutor(ITexturingUdimProtocol):
    """UDIM tile and render slot capability with explicit range bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def add_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        image_name = bounded_name(request.image_name, "image_name")
        tile_number = bounded_int(request.tile_number, MIN_UDIM_TILE, MAX_UDIM_TILE, "tile_number")
        width, height = bounded_dims(request.width, request.height)
        code = """
import bpy
image = bpy.data.images.get(__IMAGE_NAME__)
if image is None:
    raise ValueError("Target image not found")
image.source = "TILED"
tile = image.tiles.new(tile_number=__TILE_NUMBER__)
result = {"changed": True, "target_name": image.name, "reference": str(tile.number), "message": "UDIM tile added"}
"""
        for token, value in {
            "__IMAGE_NAME__": image_name,
            "__TILE_NUMBER__": tile_number,
            "__WIDTH__": width,
            "__HEIGHT__": height,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, image_name, str(tile_number))

    async def remove_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        image_name = bounded_name(request.image_name, "image_name")
        tile_number = bounded_int(request.tile_number, MIN_UDIM_TILE, MAX_UDIM_TILE, "tile_number")
        code = """
import bpy
image = bpy.data.images.get(__IMAGE_NAME__)
if image is None:
    raise ValueError("Target image not found")
tile = image.tiles.get(__TILE_NUMBER__)
if tile is None:
    raise ValueError("UDIM tile not found")
image.tiles.remove(tile)
result = {"changed": True, "target_name": image.name, "reference": str(__TILE_NUMBER__), "message": "UDIM tile removed"}
"""
        for token, value in {
            "__IMAGE_NAME__": image_name,
            "__TILE_NUMBER__": tile_number,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, image_name, str(tile_number))

    async def manage_render_slot(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        image_name = bounded_name(request.image_name, "image_name")
        slot_index = bounded_int(request.slot_index, MIN_RENDER_SLOT, MAX_RENDER_SLOT, "slot_index")
        operation = str(request.operation).upper()
        if operation not in VALID_RENDER_SLOT_OPS:
            raise ValueError(f"Unsupported render slot operation: {request.operation}")
        code = """
import bpy
image = bpy.data.images.get(__IMAGE_NAME__)
if image is None:
    raise ValueError("Target image not found")
slots = image.render_slots
if __OPERATION__ == "ADD":
    slots.new()
elif __OPERATION__ == "CLEAR":
    slots.active_index = __SLOT_INDEX__
    bpy.ops.image.clear_render_slot()
elif __OPERATION__ == "CYCLE":
    bpy.ops.image.cycle_render_slot()
else:
    slots.active_index = __SLOT_INDEX__
result = {"changed": True, "target_name": image.name, "reference": str(slots.active_index), "message": "Render slot updated"}
"""
        for token, value in {
            "__IMAGE_NAME__": image_name,
            "__SLOT_INDEX__": slot_index,
            "__OPERATION__": operation,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, image_name, str(slot_index))

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object UDIM result")
