"""FR-Shading-002: Object material slot and face assignment capability executor."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.shading.src.contract_shading_protocol import (
    IShadingCodeExecutorProtocol,
    IShadingSlotProtocol,
)
from modules.shading.src.taxonomy_shading_constant import (
    MATERIAL_SUPPORTED_OBJECT_TYPES,
    MAX_SLOT_INDEX,
)
from modules.shading.src.taxonomy_shading_vo import ShadingMutationVO
from modules.shading.src.utility_shading_helper import (
    extract_details,
    extract_int,
    extract_str,
    parse_gateway_mapping,
    validate_material_name,
    validate_slot_index,
)


class ShadingSlotExecutor(IShadingSlotProtocol):
    """Concrete capability for object material slots and face material indices."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: IShadingCodeExecutorProtocol) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_material(
        self,
        object_name: str,
        material_name: str,
        slot_index: int = 0,
    ) -> ShadingMutationVO:
        obj_name = validate_material_name(object_name, "object_name")
        mat_name = validate_material_name(material_name, "material_name")
        idx = validate_slot_index(slot_index)
        supported_types = json.dumps(sorted(MATERIAL_SUPPORTED_OBJECT_TYPES))
        code = """
import json
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found")
if obj.type not in __SUPPORTED_TYPES__:
    raise ValueError(f"Object type {obj.type} does not support materials")
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
slot_idx = __SLOT_INDEX__
while len(obj.data.materials) <= slot_idx:
    obj.data.materials.append(None)
obj.data.materials[slot_idx] = mat
result = {"target_name": obj.name, "material_name": mat.name, "operation": "set_material", "changed": True, "slot_index": slot_idx, "details": {"slot_count": len(obj.material_slots)}, "message": "Material assigned to slot"}
print(json.dumps(result))
"""
        code = (
            code.replace("__OBJECT_NAME__", json.dumps(obj_name))
            .replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__SLOT_INDEX__", str(idx))
            .replace("__SUPPORTED_TYPES__", supported_types)
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", obj_name)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="set_material",
            changed=bool(payload.get("changed", True)),
            slot_index=extract_int(payload, "slot_index", default=idx),
            details=extract_details(payload),
            message=str(payload.get("message", "Material assigned to slot")),
        )

    async def add_material_slot(
        self,
        object_name: str,
        material_name: str | None = None,
    ) -> ShadingMutationVO:
        obj_name = validate_material_name(object_name, "object_name")
        mat_name = validate_material_name(material_name, "material_name") if material_name is not None else None
        supported_types = json.dumps(sorted(MATERIAL_SUPPORTED_OBJECT_TYPES))
        code = """
import json
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found")
if obj.type not in __SUPPORTED_TYPES__:
    raise ValueError(f"Object type {obj.type} does not support materials")
mat_name = __MATERIAL_NAME__
mat = None
if mat_name is not None:
    mat = bpy.data.materials.get(mat_name)
    if mat is None:
        raise ValueError(f"Material not found: {mat_name}")
__SLOT_BOUND_CHECK__
obj.data.materials.append(mat)
new_idx = len(obj.material_slots) - 1
result = {"target_name": obj.name, "material_name": mat.name if mat else None, "operation": "add_material_slot", "changed": True, "slot_index": new_idx, "details": {"slot_count": len(obj.material_slots)}, "message": "Material slot added"}
print(json.dumps(result))
"""
        code = (
            code.replace("__OBJECT_NAME__", json.dumps(obj_name))
            .replace("__MATERIAL_NAME__", json.dumps(mat_name) if mat_name is not None else "None")
            .replace("__SUPPORTED_TYPES__", supported_types)
            .replace("__SLOT_BOUND_CHECK__", self._bound_slot_check_code())
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", obj_name)),
            material_name=extract_str(payload, "material_name"),
            operation="add_material_slot",
            changed=bool(payload.get("changed", True)),
            slot_index=extract_int(payload, "slot_index"),
            details=extract_details(payload),
            message=str(payload.get("message", "Material slot added")),
        )

    async def assign_material_to_faces(
        self,
        object_name: str,
        material_name: str,
        face_indices: tuple[int, ...],
        slot_index: int | None = None,
    ) -> ShadingMutationVO:
        obj_name = validate_material_name(object_name, "object_name")
        mat_name = validate_material_name(material_name, "material_name")
        if not face_indices:
            raise ValueError("face_indices must not be empty")
        validated_faces = [int(face_idx) for face_idx in face_indices]
        if any(face_idx < 0 for face_idx in validated_faces):
            raise ValueError("face_indices must contain non-negative integers")
        idx = validate_slot_index(slot_index) if slot_index is not None else None
        code = """
import json
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found")
if obj.type != "MESH":
    raise ValueError(f"Object type {obj.type} does not support face material assignment")
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
slot_idx = __SLOT_INDEX__
if slot_idx is None:
    existing = [i for i, slot in enumerate(obj.material_slots) if slot.material == mat]
    if existing:
        slot_idx = existing[0]
    else:
        obj.data.materials.append(mat)
        slot_idx = len(obj.material_slots) - 1
else:
    while len(obj.data.materials) <= slot_idx:
        obj.data.materials.append(None)
    obj.data.materials[slot_idx] = mat
polys = obj.data.polygons
for face_idx in __FACE_INDICES__:
    if face_idx >= len(polys):
        raise ValueError(f"Face index out of range: {face_idx}")
    polys[face_idx].material_index = slot_idx
result = {"target_name": obj.name, "material_name": mat.name, "operation": "assign_material_to_faces", "changed": True, "slot_index": slot_idx, "details": {"assigned_faces": len(__FACE_INDICES__)}, "message": "Material assigned to faces"}
print(json.dumps(result))
"""
        code = (
            code.replace("__OBJECT_NAME__", json.dumps(obj_name))
            .replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__SLOT_INDEX__", "None" if idx is None else str(idx))
            .replace("__FACE_INDICES__", json.dumps(validated_faces))
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", obj_name)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="assign_material_to_faces",
            changed=bool(payload.get("changed", True)),
            slot_index=extract_int(payload, "slot_index", default=idx),
            details=extract_details(payload),
            message=str(payload.get("message", "Material assigned to faces")),
        )

    # ─── Block 3: Module Helpers ───
    def _bound_slot_check_code(self) -> str:
        """Return the generated-code guard capping the slot count at MAX_SLOT_INDEX + 1.

        Issue 34: the guard is `>= MAX_SLOT_INDEX + 1` so at most 1025 slots
        (indices 0..1024) exist, matching the FRD bounded slot_index contract.
        """
        return f'if len(obj.material_slots) >= {MAX_SLOT_INDEX + 1}:\n    raise ValueError("Maximum material slot count exceeded")'

    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_gateway_mapping(raw)

    def __repr__(self) -> str:
        return "ShadingSlotExecutor()"
