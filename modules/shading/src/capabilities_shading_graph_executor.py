"""FR-Shading-003: Shader node graph inspection and mutation capability executor."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.shading.src.contract_shading_protocol import (
    IShadingCodeExecutorProtocol,
    IShadingGraphProtocol,
)
from modules.shading.src.taxonomy_shading_constant import (
    ALLOWED_SHADER_NODE_TYPES,
    MAX_SHADER_NODES,
)
from modules.shading.src.taxonomy_shading_vo import ShaderGraphStateVO, ShadingMutationVO
from modules.shading.src.utility_shading_helper import (
    extract_details,
    extract_int,
    extract_records,
    parse_gateway_mapping,
    validate_limit,
    validate_material_name,
)


class ShadingGraphExecutor(IShadingGraphProtocol):
    """Concrete capability for ShaderNodeTree inspection, node creation, linking, and removal."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, code_executor: IShadingCodeExecutorProtocol) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def get_shader_graph(self, material_name: str, limit: int = 100) -> ShaderGraphStateVO:
        mat_name = validate_material_name(material_name, "material_name")
        bounded_limit = validate_limit(limit)
        code = (
            (
                """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
mat.use_nodes = True
tree = mat.node_tree
nodes = [{"name": node.name, "bl_idname": node.bl_idname, "label": node.label} for node in list(tree.nodes)[:__LIMIT__]]
links = [{"from_node": link.from_node.name, "from_socket": link.from_socket.name, "to_node": link.to_node.name, "to_socket": link.to_socket.name} for link in list(tree.links)[:__LIMIT__]]
result = {"material_name": mat.name, "nodes": nodes, "links": links, "node_count": len(tree.nodes), "message": "Shader graph inspected"}
print(json.dumps(result))
"""
            )
            .replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__LIMIT__", str(bounded_limit))
        )
        payload = await self._execute(code)
        nodes = extract_records(payload, "nodes")
        links = extract_records(payload, "links")
        node_count = extract_int(payload, "node_count", default=len(nodes))
        return ShaderGraphStateVO(
            material_name=str(payload.get("material_name", mat_name)),
            nodes=nodes,
            links=links,
            node_count=node_count if node_count is not None else len(nodes),
            message=str(payload.get("message", "Shader graph inspected")),
        )

    async def add_shader_node(
        self,
        material_name: str,
        node_type: str,
        node_name: str | None = None,
    ) -> ShadingMutationVO:
        mat_name = validate_material_name(material_name, "material_name")
        bl_idname = str(node_type).strip()
        if bl_idname not in ALLOWED_SHADER_NODE_TYPES:
            raise ValueError(f"Unsupported shader node type: {bl_idname}")
        custom_name = validate_material_name(node_name, "node_name") if node_name is not None else None
        code = """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
mat.use_nodes = True
tree = mat.node_tree
if len(tree.nodes) >= __MAX_NODES__:
    raise ValueError(f"Shader node limit ({__MAX_NODES__}) reached")
node = tree.nodes.new(type=__NODE_TYPE__)
custom_name = __NODE_NAME__
if custom_name is not None:
    node.name = custom_name
result = {"target_name": node.name, "material_name": mat.name, "operation": "add_shader_node", "changed": True, "details": {"bl_idname": node.bl_idname}, "message": "Shader node added"}
print(json.dumps(result))
"""
        code = (
            code.replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__NODE_TYPE__", json.dumps(bl_idname))
            .replace("__NODE_NAME__", json.dumps(custom_name) if custom_name is not None else "None")
            .replace("__MAX_NODES__", str(MAX_SHADER_NODES))
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", custom_name or bl_idname)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="add_shader_node",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Shader node added")),
        )

    async def link_shader_nodes(
        self,
        material_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> ShadingMutationVO:
        mat_name = validate_material_name(material_name, "material_name")
        src_node = validate_material_name(from_node, "from_node")
        src_socket = validate_material_name(from_socket, "from_socket")
        dst_node = validate_material_name(to_node, "to_node")
        dst_socket = validate_material_name(to_socket, "to_socket")
        code = """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
mat.use_nodes = True
tree = mat.node_tree
src = tree.nodes.get(__FROM_NODE__)
dst = tree.nodes.get(__TO_NODE__)
if src is None or dst is None:
    raise ValueError("Source or target shader node not found")
out_sock = src.outputs.get(__FROM_SOCKET__)
in_sock = dst.inputs.get(__TO_SOCKET__)
if out_sock is None or in_sock is None:
    raise ValueError("Source or target shader socket not found")
tree.links.new(out_sock, in_sock)
result = {"target_name": mat.name, "material_name": mat.name, "operation": "link_shader_nodes", "changed": True, "details": {"from_node": src.name, "from_socket": out_sock.name, "to_node": dst.name, "to_socket": in_sock.name}, "message": "Shader nodes linked"}
print(json.dumps(result))
"""
        code = (
            code.replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__FROM_NODE__", json.dumps(src_node))
            .replace("__FROM_SOCKET__", json.dumps(src_socket))
            .replace("__TO_NODE__", json.dumps(dst_node))
            .replace("__TO_SOCKET__", json.dumps(dst_socket))
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", mat_name)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="link_shader_nodes",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Shader nodes linked")),
        )

    async def remove_shader_node(self, material_name: str, node_name: str) -> ShadingMutationVO:
        mat_name = validate_material_name(material_name, "material_name")
        target_node = validate_material_name(node_name, "node_name")
        code = (
            (
                """
import json
import bpy
mat = bpy.data.materials.get(__MATERIAL_NAME__)
if mat is None:
    raise ValueError("Material not found")
if not mat.use_nodes or mat.node_tree is None:
    raise ValueError("Material does not use shader nodes")
node = mat.node_tree.nodes.get(__NODE_NAME__)
if node is None:
    raise ValueError("Shader node not found")
mat.node_tree.nodes.remove(node)
result = {"target_name": __NODE_NAME__, "material_name": mat.name, "operation": "remove_shader_node", "changed": True, "details": {}, "message": "Shader node removed"}
print(json.dumps(result))
"""
            )
            .replace("__MATERIAL_NAME__", json.dumps(mat_name))
            .replace("__NODE_NAME__", json.dumps(target_node))
        )
        payload = await self._execute(code)
        return ShadingMutationVO(
            target_name=str(payload.get("target_name", target_node)),
            material_name=str(payload.get("material_name", mat_name)),
            operation="remove_shader_node",
            changed=bool(payload.get("changed", True)),
            details=extract_details(payload),
            message=str(payload.get("message", "Shader node removed")),
        )

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, object]:
        raw = await self._code_executor.execute_blender_code(code)
        return parse_gateway_mapping(raw)

    def __repr__(self) -> str:
        return "ShadingGraphExecutor()"
