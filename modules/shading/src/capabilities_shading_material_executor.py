"""FR-Shading-001: Material data-block management capability executor."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.shading.src.contract_shading_protocol import IShadingMaterialProtocol
from modules.shading.src.taxonomy_shading_vo import MaterialStateVO, ShadingMutationVO
from modules.shading.src.utility_shading_helper import (
    parse_gateway_mapping,
    validate_limit,
    validate_material_name,
)


class ShadingMaterialExecutor(IShadingMaterialProtocol):
    """Concrete capability for creating, duplicating, deleting, and listing materials."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_material(self, material_name: str) -> ShadingMutationVO:
        name = validate_material_name(material_name, "material_name")
        code = (
            """
import json
import bpy
name = __MATERIAL_NAME__
mat = bpy.data.materials.get(name)
created = mat is None
if mat is None:
    mat = bpy.data.materials.new(name=name)
mat.use_nodes = True
result = {"target_name": mat.name, "material_name": mat.name, "operation": "create_material", "changed": created, "details": {"use_nodes": bool(mat.use_nodes)}, "message": "Material ready"}
print(json.dumps(result))
"""
        ).replace("__MATERIAL_NAME__", json.dumps(name))
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", name)),
            material_name=str(payload.get("material_name", name)),
            operation="create_material",
            changed=bool(payload.get("changed", True)),
            details=dict(payload.get("details", {})) if isinstance(payload.get("details"), Mapping) else {},
            message=str(payload.get("message", "Material ready")),
        )

    async def duplicate_material(self, source_name: str, material_name: str) -> ShadingMutationVO:
        src = validate_material_name(source_name, "source_name")
        dst = validate_material_name(material_name, "material_name")
        code = (
            """
import json
import bpy
src_name = __SOURCE_NAME__
dst_name = __MATERIAL_NAME__
src_mat = bpy.data.materials.get(src_name)
if src_mat is None:
    raise ValueError(f"Material not found: {src_name}")
dup = src_mat.copy()
dup.name = dst_name
dup.use_nodes = True
result = {"target_name": dup.name, "material_name": dup.name, "operation": "duplicate_material", "changed": True, "details": {"source_name": src_mat.name, "use_nodes": bool(dup.use_nodes)}, "message": "Material duplicated"}
print(json.dumps(result))
"""
        ).replace("__SOURCE_NAME__", json.dumps(src)).replace("__MATERIAL_NAME__", json.dumps(dst))
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", dst)),
            material_name=str(payload.get("material_name", dst)),
            operation="duplicate_material",
            changed=bool(payload.get("changed", True)),
            details=dict(payload.get("details", {})) if isinstance(payload.get("details"), Mapping) else {},
            message=str(payload.get("message", "Material duplicated")),
        )

    async def delete_material(self, material_name: str) -> ShadingMutationVO:
        name = validate_material_name(material_name, "material_name")
        code = (
            """
import json
import bpy
name = __MATERIAL_NAME__
mat = bpy.data.materials.get(name)
if mat is None:
    raise ValueError(f"Material not found: {name}")
bpy.data.materials.remove(mat, do_unlink=True)
result = {"target_name": name, "material_name": name, "operation": "delete_material", "changed": True, "details": {}, "message": "Material deleted"}
print(json.dumps(result))
"""
        ).replace("__MATERIAL_NAME__", json.dumps(name))
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", name)),
            material_name=str(payload.get("material_name", name)),
            operation="delete_material",
            changed=bool(payload.get("changed", True)),
            details=dict(payload.get("details", {})) if isinstance(payload.get("details"), Mapping) else {},
            message=str(payload.get("message", "Material deleted")),
        )

    async def list_materials(self, limit: int = 100) -> MaterialStateVO:
        bounded_limit = validate_limit(limit)
        code = (
            """
import json
import bpy
items = []
for mat in list(bpy.data.materials)[:__LIMIT__]:
    items.append({"name": mat.name, "use_nodes": bool(mat.use_nodes), "users": int(mat.users)})
result = {"materials": items, "count": len(items), "message": "Materials listed"}
print(json.dumps(result))
"""
        ).replace("__LIMIT__", str(bounded_limit))
        payload = await self._execute(code)
        raw_materials = payload.get("materials", [])
        materials = tuple(dict(item) for item in raw_materials if isinstance(item, Mapping))
        return MaterialStateVO(
            materials=materials,
            count=int(payload.get("count", len(materials))),
            changed=False,
            message=str(payload.get("message", "Materials listed")),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_gateway_mapping(raw)

    def __repr__(self) -> str:
        return "ShadingMaterialExecutor()"
