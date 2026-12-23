"""Field subsystem executor (FR-Geometry-008) implementing IGeometryFieldProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryFieldProtocol
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryFieldRequestVO,
    GeometryNodeGroupVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import (
    build_field_metadata_code,
    build_field_node_code,
)
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import (
    parse_group_result,
    parse_mutation_result,
)


# ─── Block 1: Module Declaration ───
class GeometryFieldExecutor(IGeometryFieldProtocol):
    """Execute field and named attribute Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_field_node(self, request: GeometryFieldRequestVO) -> GeometryNodeMutationVO:
        code = build_field_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_field_node(self, request: GeometryFieldRequestVO) -> GeometryNodeMutationVO:
        code = build_field_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def query_attribute_metadata(self, request: GeometryFieldRequestVO) -> GeometryNodeGroupVO:
        code = build_field_metadata_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_group_result(result)

    # ─── Block 3: Module Helpers ───
