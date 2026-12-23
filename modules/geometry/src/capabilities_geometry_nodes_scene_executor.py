"""Scene subsystem executor (FR-Geometry-013) implementing IGeometrySceneProtocol."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometrySceneProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import VALID_SCENE_NODE_TYPES
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryNodeMutationVO,
    GeometrySceneRequestVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_scene_node_code
from modules.geometry.src.utility_geometry_nodes_gateway import execute_geometry_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometrySceneExecutor(IGeometrySceneProtocol):
    """Execute scene object, camera, collection, and viewport-reference Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_scene_reference(self, request: GeometrySceneRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_SCENE_NODE_TYPES:
            raise ValueError(f"Unsupported scene node type: {request.node_type}")
        code = build_scene_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    async def configure_scene_reference(self, request: GeometrySceneRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_SCENE_NODE_TYPES:
            raise ValueError(f"Unsupported scene node type: {request.node_type}")
        code = build_scene_node_code(request)
        result = await execute_geometry_code(self._code_executor, code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
