"""FR-Shading-004: Surface BSDF and emission shader capability executor."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping

from modules.shading.src.contract_shading_protocol import (
    IShadingCodeExecutorProtocol,
    IShadingSurfaceProtocol,
)
from modules.shading.src.taxonomy_shading_constant import (
    EMISSION_STRENGTH_MAX,
    IOR_MAX,
    IOR_MIN,
)
from modules.shading.src.taxonomy_shading_vo import ShadingMutationVO
from modules.shading.src.utility_shading_helper import (
    extract_details,
    parse_gateway_mapping,
    validate_material_name,
    validate_rgba,
    validate_unit_scalar,
)


class ShadingSurfaceExecutor(IShadingSurfaceProtocol):
    """Concrete capability for Principled BSDF and emission shader configuration."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: IShadingCodeExecutorProtocol) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def configure_principled_bsdf(
        self,
        material_name: str,
        base_color: tuple[float, float, float, float] | None = None,
        metallic: float | None = None,
        roughness: float | None = None,
        ior: float | None = None,
        transmission_weight: float | None = None,
    ) -> ShadingMutationVO:
        mat_name = validate_material_name(material_name, "material_name")
        norm_color = validate_rgba(base_color, "base_color") if base_color is not None else None
        norm_metallic = validate_unit_scalar(metallic, "metallic") if metallic is not None else None
        norm_roughness = validate_unit_scalar(roughness, "roughness") if roughness is not None else None
        norm_transmission = (
            validate_unit_scalar(transmission_weight, "transmission_weight")
            if transmission_weight is not None
            else None
        )
        norm_ior: float | None = None
        if ior is not None:
            norm_ior = float(ior)
            if not math.isfinite(norm_ior) or not IOR_MIN <= norm_ior <= IOR_MAX:
                raise ValueError(f"ior must be a finite number in [{IOR_MIN}, {IOR_MAX}]")

        code = """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF") or next(
    (node for node in mat.node_tree.nodes if getattr(node, "bl_idname", "") == "ShaderNodeBsdfPrincipled"),
    None,
)
if bsdf is None:
    raise ValueError("Material has no Principled BSDF node")
if __BASE_COLOR__ is not None:
    bsdf.inputs["Base Color"].default_value = tuple(__BASE_COLOR__)
if __METALLIC__ is not None:
    bsdf.inputs["Metallic"].default_value = float(__METALLIC__)
if __ROUGHNESS__ is not None:
    bsdf.inputs["Roughness"].default_value = float(__ROUGHNESS__)
if __IOR__ is not None and "IOR" in bsdf.inputs:
    bsdf.inputs["IOR"].default_value = float(__IOR__)
if __TRANSMISSION__ is not None:
    for sock_name in ("Transmission Weight", "Transmission"):
        if sock_name in bsdf.inputs:
            bsdf.inputs[sock_name].default_value = float(__TRANSMISSION__)
            break
result = {"target_name": mat.name, "material_name": mat.name, "operation": "configure_principled_bsdf", "changed": True, "details": {"metallic": float(bsdf.inputs["Metallic"].default_value), "roughness": float(bsdf.inputs["Roughness"].default_value)}, "message": "Principled BSDF configured"}
print(json.dumps(result))
"""
        code = (
            code.replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__BASE_COLOR__", json.dumps(list(norm_color)) if norm_color is not None else "None")
            .replace("__METALLIC__", str(norm_metallic) if norm_metallic is not None else "None")
            .replace("__ROUGHNESS__", str(norm_roughness) if norm_roughness is not None else "None")
            .replace("__IOR__", str(norm_ior) if norm_ior is not None else "None")
            .replace("__TRANSMISSION__", str(norm_transmission) if norm_transmission is not None else "None")
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", mat_name)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="configure_principled_bsdf",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Principled BSDF configured")),
        )

    async def set_emission_shader(
        self,
        material_name: str,
        emission_color: tuple[float, float, float, float] | None = None,
        emission_strength: float | None = None,
    ) -> ShadingMutationVO:
        mat_name = validate_material_name(material_name, "material_name")
        norm_color = validate_rgba(emission_color, "emission_color") if emission_color is not None else None
        norm_strength: float | None = None
        if emission_strength is not None:
            norm_strength = float(emission_strength)
            if not math.isfinite(norm_strength) or not 0.0 <= norm_strength <= EMISSION_STRENGTH_MAX:
                raise ValueError(f"emission_strength must be a finite number in [0.0, {EMISSION_STRENGTH_MAX}]")

        code = """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
mat.use_nodes = True
node = mat.node_tree.nodes.get("Emission") or mat.node_tree.nodes.get("Principled BSDF")
if node is None:
    raise ValueError("Material has no Emission or Principled BSDF node")
if __EMISSION_COLOR__ is not None:
    for sock_name in ("Emission Color", "Emission", "Color"):
        if sock_name in node.inputs:
            node.inputs[sock_name].default_value = tuple(__EMISSION_COLOR__)
            break
if __EMISSION_STRENGTH__ is not None:
    for sock_name in ("Emission Strength", "Strength"):
        if sock_name in node.inputs:
            node.inputs[sock_name].default_value = float(__EMISSION_STRENGTH__)
            break
result = {"target_name": mat.name, "material_name": mat.name, "operation": "set_emission_shader", "changed": True, "details": {"node_name": node.name}, "message": "Emission shader updated"}
print(json.dumps(result))
"""
        code = (
            code.replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__EMISSION_COLOR__", json.dumps(list(norm_color)) if norm_color is not None else "None")
            .replace("__EMISSION_STRENGTH__", str(norm_strength) if norm_strength is not None else "None")
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", mat_name)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="set_emission_shader",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Emission shader updated")),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_gateway_mapping(raw)

    def __repr__(self) -> str:
        return "ShadingSurfaceExecutor()"
