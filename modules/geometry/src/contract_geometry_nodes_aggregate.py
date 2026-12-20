"""Geometry Nodes domain contract: aggregate facade."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_geometry_nodes_vo import (
    GeometryOperationRequest,
    GeometryOperationResult,
)


class IGeometryNodesAggregate(ABC):
    """Aggregate facade for Geometry Nodes operations.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_geometry_nodes_protocol``.
    """

    @abstractmethod
    async def execute(self, request: GeometryOperationRequest) -> GeometryOperationResult:
        """Dispatch one Geometry Nodes operation by the request VO type."""
        ...
