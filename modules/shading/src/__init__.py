"""Shading domain — taxonomy types, contracts, orchestrator, and container."""

from . import (
    taxonomy_shading_constant,
    taxonomy_shading_vo,
)
from .agent_shading_orchestrator import ShadingOrchestrator
from .contract_shading_aggregate import IShadingAggregate
from .contract_shading_protocol import (
    IShadingGraphProtocol,
    IShadingLightLinkingProtocol,
    IShadingMaterialProtocol,
    IShadingSlotProtocol,
    IShadingSurfaceProtocol,
)
from .root_shading_container import ShadingContainer, create_shading_feature

__all__ = [
    "IShadingAggregate",
    "IShadingGraphProtocol",
    "IShadingLightLinkingProtocol",
    "IShadingMaterialProtocol",
    "IShadingSlotProtocol",
    "IShadingSurfaceProtocol",
    "ShadingContainer",
    "ShadingOrchestrator",
    "create_shading_feature",
    "taxonomy_shading_constant",
    "taxonomy_shading_vo",
]
