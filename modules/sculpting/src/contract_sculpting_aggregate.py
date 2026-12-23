"""Sculpting domain contract: sculpting aggregate.

FR-Sculpting-001: Sculpt Mode & Symmetry
FR-Sculpting-002: Brush Stroke
FR-Sculpting-003: Dynamic Topology
FR-Sculpting-004: Multiresolution & Remesh
FR-Sculpting-005: Sculpt Mask
FR-Sculpting-006: Face Sets

Agent implements this aggregate.
Surface layers depend on this facade.
"""

from __future__ import annotations

from .contract_sculpting_protocol import (
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingFaceSetProtocol,
    ISculptingMaskProtocol,
    ISculptingModeProtocol,
    ISculptingRemeshProtocol,
)
from .taxonomy_sculpting_vo import (
    DyntopoRequestVO,
    FaceSetRequestVO,
    SculptingMutationVO,
    SculptMaskRequestVO,
    SculptModeRequestVO,
    SculptRemeshRequestVO,
    SculptStrokeRequestVO,
)


class ISculptingAggregate(
    ISculptingModeProtocol,
    ISculptingBrushProtocol,
    ISculptingDyntopoProtocol,
    ISculptingRemeshProtocol,
    ISculptingMaskProtocol,
    ISculptingFaceSetProtocol,
):
    """Facade for sculpting feature behavior across all six subsystems."""


# Aggregate-level aliases exposed at the facade.
SculptModeRequest = SculptModeRequestVO
SculptStrokeRequest = SculptStrokeRequestVO
DyntopoRequest = DyntopoRequestVO
SculptRemeshRequest = SculptRemeshRequestVO
SculptMaskRequest = SculptMaskRequestVO
FaceSetRequest = FaceSetRequestVO
SculptingMutation = SculptingMutationVO
