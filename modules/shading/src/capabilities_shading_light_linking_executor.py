"""FR-Shading-005: Per-object/collection receiver & blocker light-linking executor."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.shading.src.contract_shading_protocol import (
    IShadingCodeExecutorProtocol,
    IShadingLightLinkingProtocol,
)
from modules.shading.src.taxonomy_shading_constant import (
    LIGHT_LINKING_ROLES,
    LIGHT_LINKING_STATES,
)
from modules.shading.src.taxonomy_shading_vo import ShadingMutationVO
from modules.shading.src.utility_shading_helper import (
    extract_details,
    parse_gateway_mapping,
    validate_material_name,
)


class ShadingLightLinkingExecutor(IShadingLightLinkingProtocol):
    """Concrete capability for Blender 4.0+/5.2 light-linking receiver/blocker collections."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: IShadingCodeExecutorProtocol) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def set_light_linking(
        self,
        light_name: str,
        target_name: str,
        role: str = "RECEIVER",
        link_state: str = "INCLUDE",
    ) -> ShadingMutationVO:
        light = validate_material_name(light_name, "light_name")
        target = validate_material_name(target_name, "target_name")
        norm_role = str(role).strip().upper()
        norm_state = str(link_state).strip().upper()
        if norm_role not in LIGHT_LINKING_ROLES:
            raise ValueError(f"role must be one of {sorted(LIGHT_LINKING_ROLES)}")
        if norm_state not in LIGHT_LINKING_STATES:
            raise ValueError(f"link_state must be one of {sorted(LIGHT_LINKING_STATES)}")

        code = """
import json
import bpy
light_obj = bpy.data.objects.get(__LIGHT_NAME__)
if light_obj is None:
    raise ValueError("Light object not found")
if light_obj.type != "LIGHT":
    raise ValueError(f"Object {light_obj.name} is not a LIGHT")
target_obj = bpy.data.objects.get(__TARGET_NAME__)
target_col = bpy.data.collections.get(__TARGET_NAME__) if target_obj is None else None
if target_obj is None and target_col is None:
    raise ValueError("Light linking target object or collection not found")
linking = light_obj.light_linking
col_attr = "receiver_collection" if __ROLE__ == "RECEIVER" else "blocker_collection"
col = getattr(linking, col_attr, None)
if col is None:
    if __LINK_STATE__ == "INCLUDE":
        col = bpy.data.collections.new(f"{light_obj.name}_{__ROLE__.lower()}_linking")
        setattr(linking, col_attr, col)
changed = False
if col is not None:
    if __LINK_STATE__ == "INCLUDE":
        if target_obj is not None and target_obj not in col.objects:
            col.objects.link(target_obj)
            changed = True
        if target_col is not None and target_col not in col.children:
            col.children.link(target_col)
            changed = True
    else:
        if target_obj is not None and target_obj in col.objects:
            col.objects.unlink(target_obj)
            changed = True
        if target_col is not None and target_col in col.children:
            col.children.unlink(target_col)
            changed = True
col_name = col.name if col is not None else None
result = {"target_name": light_obj.name, "material_name": None, "operation": "set_light_linking", "changed": changed, "details": {"target": __TARGET_NAME__, "role": __ROLE__, "link_state": __LINK_STATE__, "collection": col_name}, "message": "Light linking updated"}
print(json.dumps(result))
"""
        code = (
            code.replace("__LIGHT_NAME__", json.dumps(light))
            .replace("__TARGET_NAME__", json.dumps(target))
            .replace("__ROLE__", json.dumps(norm_role))
            .replace("__LINK_STATE__", json.dumps(norm_state))
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", light)),
            operation="set_light_linking",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Light linking updated")),
        )

    async def get_light_linking(self, light_name: str) -> ShadingMutationVO:
        light = validate_material_name(light_name, "light_name")
        code = (
            """
import json
import bpy
light_obj = bpy.data.objects.get(__LIGHT_NAME__)
if light_obj is None:
    raise ValueError("Light object not found")
if light_obj.type != "LIGHT":
    raise ValueError(f"Object {light_obj.name} is not a LIGHT")
linking = light_obj.light_linking
receivers = [obj.name for obj in linking.receiver_collection.objects] if linking.receiver_collection else []
blockers = [obj.name for obj in linking.blocker_collection.objects] if linking.blocker_collection else []
result = {"target_name": light_obj.name, "material_name": None, "operation": "get_light_linking", "changed": False, "details": {"receivers": receivers, "blockers": blockers}, "message": "Light linking inspected"}
print(json.dumps(result))
"""
        ).replace("__LIGHT_NAME__", json.dumps(light))
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", light)),
            operation="get_light_linking",
            changed=False,
            details=extract_details(payload),
            message=str(payload.get("message", "Light linking inspected")),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_gateway_mapping(raw)

    def __repr__(self) -> str:
        return "ShadingLightLinkingExecutor()"
