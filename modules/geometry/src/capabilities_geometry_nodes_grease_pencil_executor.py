"""Grease pencil subsystem executor (FR-Geometry-014) implementing IGeometryGreasePencilProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryGreasePencilProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import VALID_GREASE_PENCIL_NODE_TYPES
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryGreasePencilRequestVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_grease_pencil_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryGreasePencilExecutor(IGeometryGreasePencilProtocol):
    """Execute grease-pencil conversion and layer-operations Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_grease_pencil_node(self, request: GeometryGreasePencilRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_GREASE_PENCIL_NODE_TYPES:
            raise ValueError(f"Unsupported grease pencil node type: {request.node_type}")
        code = build_grease_pencil_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_grease_pencil_node(self, request: GeometryGreasePencilRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_GREASE_PENCIL_NODE_TYPES:
            raise ValueError(f"Unsupported grease pencil node type: {request.node_type}")
        code = build_grease_pencil_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
