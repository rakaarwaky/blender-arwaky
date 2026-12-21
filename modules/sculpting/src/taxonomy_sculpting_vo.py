"""Sculpting taxonomy value objects."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import NewType

SymmetryAxes = NewType("SymmetryAxes", tuple[bool, bool, bool])


@dataclass(frozen=True)
class SculptStrokePointVO:
    """Single 3D stroke sample point with pressure."""

    location: tuple[float, float, float]
    pressure: float = 1.0


@dataclass(frozen=True)
class SculptModeRequestVO:
    """FR-Sculpting-001: Request for Sculpt Mode, symmetry, and pivot updates."""

    object_name: str
    enabled: bool = True
    symmetry_x: bool = False
    symmetry_y: bool = False
    symmetry_z: bool = False
    direction: str = "POSITIVE_X"
    pivot_mode: str = "ORIGIN"
    optimize: bool = False
    correlation_id: str | None = None


@dataclass(frozen=True)
class SculptStrokeRequestVO:
    """FR-Sculpting-002: Request for brush strokes and mesh/cloth filters."""

    object_name: str
    brush_type: str = "DRAW"
    radius: float = 50.0
    strength: float = 0.5
    stroke_points: tuple[SculptStrokePointVO, ...] = field(default_factory=tuple)
    filter_type: str = "SMOOTH"
    correlation_id: str | None = None


@dataclass(frozen=True)
class DyntopoRequestVO:
    """FR-Sculpting-003: Request for Dynamic Topology configuration and flood fill."""

    object_name: str
    enabled: bool = True
    detail_size: float = 12.0
    refine_method: str = "SUBDIVIDE_COLLAPSE"
    type_method: str = "RELATIVE"
    flood_fill: bool = False
    correlation_id: str | None = None


@dataclass(frozen=True)
class SculptRemeshRequestVO:
    """FR-Sculpting-004: Request for Multiresolution and voxel/quad remeshing."""

    object_name: str
    mode: str = "VOXEL"
    levels: int = 1
    sculpt_levels: int = 1
    render_levels: int = 1
    voxel_size: float = 0.05
    target_faces: int = 5000
    preserve_volume: bool = True
    correlation_id: str | None = None


@dataclass(frozen=True)
class SculptMaskRequestVO:
    """FR-Sculpting-005: Request for sculpt mask initialization, filtering, cavity, and extraction."""

    object_name: str
    operation: str = "INIT"
    init_mode: str = "RANDOM_PER_VERTEX"
    filter_type: str = "SMOOTH"
    iterations: int = 1
    threshold: float = 0.5
    extracted_name: str = ""
    correlation_id: str | None = None


@dataclass(frozen=True)
class FaceSetRequestVO:
    """FR-Sculpting-006: Request for sculpt face set creation, initialization, editing, and extraction."""

    object_name: str
    init_mode: str = "LOOSE_PARTS"
    edit_mode: str = "GROW"
    strength: float = 0.5
    extracted_name: str = ""
    correlation_id: str | None = None


@dataclass(frozen=True)
class SculptingMutationVO:
    """Canonical sculpting mutation response across all six sculpting protocols."""

    object_name: str
    operation: str
    changed: bool
    sculpt_mode_active: bool = False
    symmetry_axes: SymmetryAxes = SymmetryAxes((False, False, False))
    dyntopo_enabled: bool = False
    vertex_count: int = 0
    face_count: int = 0
    extracted_object_name: str | None = None
    correlation_id: str | None = None
    message: str = ""
