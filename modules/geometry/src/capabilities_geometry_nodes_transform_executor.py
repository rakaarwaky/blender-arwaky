"""Transform subsystem executor (FR-Geometry-009) implementing IGeometryTransformProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryTransformProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import VALID_TRANSFORM_NODE_TYPES
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryNodeMutationVO,
    GeometryTransformRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_transform_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryTransformExecutor(IGeometryTransformProtocol):
    """Execute join, separate, and spatial transform Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def join_geometry(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_TRANSFORM_NODE_TYPES:
            raise ValueError(f"Unsupported transform node type: {request.node_type}")
        code = build_transform_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def separate_geometry(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_TRANSFORM_NODE_TYPES:
            raise ValueError(f"Unsupported transform node type: {request.node_type}")
        code = build_transform_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def set_position(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_TRANSFORM_NODE_TYPES:
            raise ValueError(f"Unsupported transform node type: {request.node_type}")
        code = build_transform_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def apply_transform(self, request: GeometryTransformRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_TRANSFORM_NODE_TYPES:
            raise ValueError(f"Unsupported transform node type: {request.node_type}")
        code = build_transform_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
