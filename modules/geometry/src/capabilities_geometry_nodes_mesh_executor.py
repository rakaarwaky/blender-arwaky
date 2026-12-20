"""Mesh subsystem executor (FR-Geometry-002) implementing IGeometryMeshProtocol."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryMeshProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import (
    VALID_MESH_PRIMITIVE_TYPES,
    VALID_MESH_TOPOLOGY_TYPES,
)
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryMeshRequestVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_mesh_node_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryMeshExecutor(IGeometryMeshProtocol):
    """Execute mesh primitive and topological Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_mesh_primitive(self, request: GeometryMeshRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_MESH_PRIMITIVE_TYPES:
            raise ValueError(f"Unsupported mesh primitive node type: {request.node_type}")
        code = build_mesh_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    async def configure_mesh_topology(self, request: GeometryMeshRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_MESH_TOPOLOGY_TYPES:
            raise ValueError(f"Unsupported mesh topology node type: {request.node_type}")
        code = build_mesh_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object Geometry Nodes result")
        return result
