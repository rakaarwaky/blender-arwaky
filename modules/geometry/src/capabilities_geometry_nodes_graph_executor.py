"""Graph subsystem executor (FR-Geometry-001) implementing IGeometryGraphProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryGraphProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import DEFAULT_INSPECT_LIMIT
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryGraphRequestVO,
    GeometryNodeGroupVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import (
    build_bake_modifier_code,
    build_bind_modifier_code,
    build_create_group_code,
    build_inspect_group_code,
    build_instantiate_node_group_code,
    build_set_link_code,
)
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import (
    parse_group_result,
    parse_mutation_result,
)


# ─── Block 1: Module Declaration ───
class GeometryGraphExecutor(IGeometryGraphProtocol):
    """Execute graph-level Geometry Nodes operations through the injected gateway."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def inspect_group(self, group_name: str, limit: int = DEFAULT_INSPECT_LIMIT) -> GeometryNodeGroupVO:
        code = build_inspect_group_code(group_name, limit)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_group_result(result)

    async def create_group(self, group_name: str, object_name: str | None = None) -> GeometryNodeMutationVO:
        code = build_create_group_code(group_name, object_name)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, group_name)

    async def set_link(
        self,
        group_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> GeometryNodeMutationVO:
        code = build_set_link_code(group_name, from_node, from_socket, to_node, to_socket)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, group_name)

    async def bind_modifier(
        self,
        object_name: str,
        group_name: str,
        enabled: bool | None = None,
    ) -> GeometryNodeMutationVO:
        code = build_bind_modifier_code(object_name, group_name, enabled)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, group_name)

    async def bake_modifier(self, request: GeometryGraphRequestVO) -> GeometryNodeMutationVO:
        code = build_bake_modifier_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def instantiate_node_group(self, request: GeometryGraphRequestVO) -> GeometryNodeMutationVO:
        code = build_instantiate_node_group_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
