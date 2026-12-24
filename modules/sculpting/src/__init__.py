"""Sculpting domain shared contracts, taxonomy, and composition root."""

from __future__ import annotations

from .agent_sculpting_orchestrator import SculptingOrchestrator
from .contract_sculpting_aggregate import ISculptingAggregate
from .contract_sculpting_protocol import (
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingFaceSetProtocol,
    ISculptingMaskProtocol,
    ISculptingModeProtocol,
    ISculptingRemeshProtocol,
)
from .root_sculpting_container import SculptingContainer, create_sculpting_container, create_sculpting_feature
from .taxonomy_sculpting_event import (
    DyntopoUpdatedEvent,
    FaceSetUpdatedEvent,
    SculptingModeUpdatedEvent,
    SculptingStrokeAppliedEvent,
    SculptMaskUpdatedEvent,
    SculptRemeshCompletedEvent,
)
from .taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptingMutationVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokePointVO,
    SculptStrokeRequestVO,
)

__all__ = [
    "ISculptingAggregate",
    "ISculptingBrushProtocol",
    "ISculptingDyntopoProtocol",
    "ISculptingFaceSetProtocol",
    "ISculptingMaskProtocol",
    "ISculptingModeProtocol",
    "ISculptingRemeshProtocol",
    "SculptingContainer",
    "SculptingOrchestrator",
    "create_sculpting_container",
    "create_sculpting_feature",
    "DyntopoUpdatedEvent",
    "FaceSetUpdatedEvent",
    "SculptingModeUpdatedEvent",
    "SculptingStrokeAppliedEvent",
    "SculptMaskUpdatedEvent",
    "SculptRemeshCompletedEvent",
    "DyntopoRequestVO",
    "FaceSetRequestVO",
    "SculptingMutationVO",
    "SculptMaskRequestVO",
    "SculptModeRequestVO",
    "SculptRemeshRequestVO",
    "SculptStrokePointVO",
    "SculptStrokeRequestVO",
]
