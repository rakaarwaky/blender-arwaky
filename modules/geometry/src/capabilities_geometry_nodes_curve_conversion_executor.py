"""Curve conversion subsystem executor (FR-Geometry-005) implementing IGeometryCurveConversionProtocol."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.geometry.src.contract_geometry_nodes_protocol import IGeometryCurveConversionProtocol
from modules.geometry.src.taxonomy_geometry_nodes_vo import (
    GeometryCurveConversionRequestVO,
    GeometryNodeMutationVO,
)
from modules.geometry.src.utility_geometry_nodes_code_builder import build_curve_conversion_code
from modules.geometry.src.utility_geometry_nodes_result_parser import parse_mutation_result


# ─── Block 1: Module Declaration ───
class GeometryCurveConversionExecutor(IGeometryCurveConversionProtocol):
    """Execute curve-to-mesh/points/grease-pencil conversion Geometry Nodes operations."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_curve_conversion(self, request: GeometryCurveConversionRequestVO) -> GeometryNodeMutationVO:
        code = build_curve_conversion_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    async def configure_curve_conversion(self, request: GeometryCurveConversionRequestVO) -> GeometryNodeMutationVO:
        code = build_curve_conversion_code(request)
        result = await self._execute(code)
        return parse_mutation_result(result, request.group_name)

    # ─── Block 3: Module Helpers ───
    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object Geometry Nodes result")
        return result
