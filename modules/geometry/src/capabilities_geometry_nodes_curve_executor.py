"""Curve subsystem executor (FR-Geometry-004) implementing IGeometryCurveProtocol."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryCurveProtocol
from modules.geometry.src.taxonomy_geometry_nodes_constant import (
    VALID_CURVE_PRIMITIVE_TYPES,
    VALID_CURVE_SPLINE_TYPES,
)
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryCurveRequestVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_curve_node_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryCurveExecutor(IGeometryCurveProtocol):
    """Execute curve primitive and spline editing Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_curve_primitive(self, request: GeometryCurveRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_CURVE_PRIMITIVE_TYPES:
            raise ValueError(f"Unsupported curve primitive node type: {request.node_type}")
        code = build_curve_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    async def configure_curve_spline(self, request: GeometryCurveRequestVO) -> GeometryNodeMutationVO:
        if request.node_type not in VALID_CURVE_SPLINE_TYPES:
            raise ValueError(f"Unsupported curve spline node type: {request.node_type}")
        code = build_curve_node_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object Geometry Nodes result")
        return result
