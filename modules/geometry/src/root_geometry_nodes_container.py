"""Composition root for the Geometry Nodes AES feature."""

from __future__ import annotations

from typing import Any

from modules.geometry.src.agent_geometry_nodes_orchestrator import GeometryNodesOrchestrator
from modules.geometry.src.capabilities_geometry_nodes_curve_conversion_executor import (
    GeometryCurveConversionExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_curve_executor import (
    GeometryCurveExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_field_executor import (
    GeometryFieldExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_graph_executor import (
    GeometryGraphExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_instance_executor import (
    GeometryInstanceExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_mesh_conversion_executor import (
    GeometryMeshConversionExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_mesh_executor import (
    GeometryMeshExecutor,
)
from modules.geometry.src.capabilities_geometry_nodes_points_executor import (
    GeometryPointsExecutor,
)


class GeometryNodesContainer:
    """Wire the injected gateway executors to the Geometry Nodes agent."""

    def __init__(self, code_executor: Any) -> None:
        self._orchestrator = GeometryNodesOrchestrator(
            graph=GeometryGraphExecutor(code_executor),
            mesh=GeometryMeshExecutor(code_executor),
            mesh_conversion=GeometryMeshConversionExecutor(code_executor),
            curve=GeometryCurveExecutor(code_executor),
            curve_conversion=GeometryCurveConversionExecutor(code_executor),
            points=GeometryPointsExecutor(code_executor),
            instance=GeometryInstanceExecutor(code_executor),
            field=GeometryFieldExecutor(code_executor),
        )

    @property
    def aggregate(self) -> GeometryNodesOrchestrator:
        return self._orchestrator


def create_geometry_nodes_feature(code_executor: Any) -> GeometryNodesOrchestrator:
    """Create the fully wired Geometry Nodes feature aggregate."""
    return GeometryNodesContainer(code_executor).aggregate
