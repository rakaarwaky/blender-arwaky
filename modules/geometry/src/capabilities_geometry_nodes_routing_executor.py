"""Routing subsystem executor (FR-Geometry-015) implementing IGeometryRoutingProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryRoutingProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import VALID_ROUTING_NODE_TYPES
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryNodeMutationVO,
    GeometryRoutingRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_routing_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryRoutingExecutor(IGeometryRoutingProtocol):
    """Execute flow-control, list-operation, and geometry-routing Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_routing_node(self, request: GeometryRoutingRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_ROUTING_NODE_TYPES:
            raise ValueError(f"Unsupported routing node type: {request.node_type}")
        code = build_routing_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_routing_node(self, request: GeometryRoutingRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_ROUTING_NODE_TYPES:
            raise ValueError(f"Unsupported routing node type: {request.node_type}")
        code = build_routing_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
