"""UV subsystem executor (FR-Geometry-010) implementing IGeometryUVProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryUVProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import VALID_UV_NODE_TYPES
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryNodeMutationVO,
    GeometryUVRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_uv_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryUVExecutor(IGeometryUVProtocol):
    """Execute UV coordinate and material-assignment Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_uv_node(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_UV_NODE_TYPES:
            raise ValueError(f"Unsupported UV node type: {request.node_type}")
        code = build_uv_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_uv_node(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_UV_NODE_TYPES:
            raise ValueError(f"Unsupported UV node type: {request.node_type}")
        code = build_uv_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def assign_material(self, request: GeometryUVRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_UV_NODE_TYPES:
            raise ValueError(f"Unsupported UV node type: {request.node_type}")
        if request.material_name is None:
            raise ValueError("assign_material requires material_name")
        code = build_uv_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
