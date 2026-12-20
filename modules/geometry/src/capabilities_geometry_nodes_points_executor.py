"""Points subsystem executor (FR-Geometry-006) implementing IGeometryPointsProtocol."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryPointsProtocol
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryNodeMutationVO,
    GeometryPointsRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_points_node_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryPointsExecutor(IGeometryPointsProtocol):
    """Execute point creation, distribution, and instancing Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_points_node(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO:
        code = build_points_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    async def configure_points_node(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO:
        code = build_points_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    async def distribute_points(self, request: GeometryPointsRequestVO) -> GeometryNodeMutationVO:
        code = build_points_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object Geometry Nodes result")
        return result
