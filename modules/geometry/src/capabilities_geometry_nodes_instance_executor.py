"""Instance subsystem executor (FR-Geometry-007) implementing IGeometryInstanceProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryInstanceProtocol
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryInstanceRequestVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_instance_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryInstanceExecutor(IGeometryInstanceProtocol):
    """Execute instance transform, rotation, scale, and clustering Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_instance_transform(self, request: GeometryInstanceRequestVO) -> GeometryNodeMutationVO:
        code = build_instance_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_instance_transform(self, request: GeometryInstanceRequestVO) -> GeometryNodeMutationVO:
        code = build_instance_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
