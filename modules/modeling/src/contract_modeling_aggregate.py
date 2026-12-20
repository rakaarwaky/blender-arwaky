"""Modeling domain contract: aggregate interface.

Combines all 10 modeling protocols into a single facade for ModelingOrchestrator.
Part A implements FR-Modeling-001..005; FR-Modeling-006..010 and the concrete
ModelingOrchestrator are implemented in Part B.
"""

from __future__ import annotations

from abc import abstractmethod

from .contract_modeling_protocol import (
    IModelingCleanupProtocol,
    IModelingInspectionProtocol,
    IModelingMeshTransformProtocol,
    IModelingModifierProtocol,
    IModelingNormalsProtocol,
    IModelingObjectTransformProtocol,
    IModelingPrimitiveProtocol,
    IModelingTopologyProtocol,
    IModelingUvLayoutProtocol,
    IModelingVertexAttributeProtocol,
)
from .taxonomy_modeling_vo import ModelingRequestVO, ModelingResponseVO


class IModelingAggregate(
    IModelingInspectionProtocol,
    IModelingPrimitiveProtocol,
    IModelingTopologyProtocol,
    IModelingCleanupProtocol,
    IModelingNormalsProtocol,
    IModelingMeshTransformProtocol,
    IModelingObjectTransformProtocol,
    IModelingModifierProtocol,
    IModelingUvLayoutProtocol,
    IModelingVertexAttributeProtocol,
):
    """Facade for modeling feature behavior across FR-Modeling-001..010."""

    @abstractmethod
    async def execute(self, request: ModelingRequestVO) -> ModelingResponseVO:
        """Dispatch a modeling operation by request VO type."""
        ...
