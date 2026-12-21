"""Capability: Texturing procedural texture executor.

FR-Texturing-005: Procedural texture and TextureNodeTree operations.
Validates texture type allowlist and node count bounds (<= 256) before
delegating to the gateway.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

from modules.texturing.src.contract_texturing_protocol import ITexturingProceduralProtocol
from modules.texturing.src.taxonomy_texturing_constant import (
    ALLOWED_PROCEDURAL_TEXTURES,
    MAX_TEXTURE_NODES,
)
from modules.texturing.src.taxonomy_texturing_vo import (
    ProceduralTextureRequestVO,
    TexturingMutationVO,
)
from modules.texturing.src.utility_texturing_helper import (
    bounded_name,
    parse_mutation,
)


class TexturingProceduralExecutor(ITexturingProceduralProtocol):
    """Procedural texture capability with allowlist and node-count bounds."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_texture(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO:
        texture_name = bounded_name(request.texture_name, "texture_name")
        texture_type = str(request.texture_type).upper()
        if texture_type not in ALLOWED_PROCEDURAL_TEXTURES:
            raise ValueError(f"Unsupported procedural texture type: {request.texture_type}")
        # Restrict attribute writes to a small allowlist of texture fields so callers cannot
        # mutate unintended Blender properties (e.g., `name`, `type`, `use_nodes`).
        allowed_texture_attrs = frozenset(
            {
                "noise_scale",
                "noise_depth",
                "intensity",
                "brightness",
                "contrast",
                "turbulence",
                "weight",
                "stiffness",
                "roughness",
                "wave_scale",
                "wave_distortion",
                "wave_direction",
                "wave_detail",
                "hardness",
                "octaves",
                "color1",
                "color2",
            }
        )
        safe_params = {key: value for key, value in dict(request.parameters).items() if key in allowed_texture_attrs}
        code = """
import bpy
tex = bpy.data.textures.get(__TEXTURE_NAME__)
if tex is None:
    tex = bpy.data.textures.new(__TEXTURE_NAME__, type=__TEXTURE_TYPE__)
else:
    tex.type = __TEXTURE_TYPE__
for key, val in __PARAMETERS__.items():
    if hasattr(tex, key):
        setattr(tex, key, val)
result = {"changed": True, "target_name": tex.name, "reference": tex.type, "message": "Procedural texture created"}
"""
        for token, value in {
            "__TEXTURE_NAME__": texture_name,
            "__TEXTURE_TYPE__": texture_type,
            "__PARAMETERS__": safe_params,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, texture_name, texture_type)

    async def configure_texture_nodes(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO:
        texture_name = bounded_name(request.texture_name, "texture_name")
        if len(request.node_specs) > MAX_TEXTURE_NODES:
            raise ValueError(f"Texture node count must be <= {MAX_TEXTURE_NODES}")
        node_specs = [dict(spec) for spec in request.node_specs]
        code = """
import bpy
tex = bpy.data.textures.get(__TEXTURE_NAME__)
if tex is None:
    raise ValueError("Target texture not found")
tex.use_nodes = True
tree = tex.node_tree
created = []
for spec in __NODE_SPECS__:
    node_type = str(spec.get("node_type", "TextureNodeTexNoise"))
    node = tree.nodes.new(node_type)
    if spec.get("name"):
        node.name = str(spec["name"])
    created.append(node.name)
result = {"changed": True, "target_name": tex.name, "reference": str(len(created)), "message": "Texture nodes configured"}
"""
        for token, value in {
            "__TEXTURE_NAME__": texture_name,
            "__NODE_SPECS__": node_specs,
        }.items():
            code = code.replace(token, json.dumps(value))
        result = await self._execute(code)
        return parse_mutation(result, texture_name, str(len(node_specs)))

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if isinstance(result, Mapping):
            return result
        raise RuntimeError("Gateway returned a non-object procedural texture result")
