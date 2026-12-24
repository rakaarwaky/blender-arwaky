"""Modeling taxonomy value objects.

Immutable request and response Value Objects for FR-Modeling-001 through FR-Modeling-010.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from modules.shared.src.taxonomy_core_vo import ObjectName, Prompt

# ─── Request Value Objects ───────────────────────────────────────────────────


@dataclass(frozen=True)
class MeshInspectionRequestVO:
    """Request VO for FR-Modeling-001: Mesh Inspection."""

    object_name: ObjectName | str
    limit: int = 100


@dataclass(frozen=True)
class PrimitiveCreationRequestVO:
    """Request VO for FR-Modeling-002: Primitive Creation.

    An empty ``name`` is intentionally allowed so Blender assigns its default
    object name (for example ``Cube`` or ``Light``).
    """

    primitive_type: str
    name: str = ""
    location: tuple[float, float, float] = (0.0, 0.0, 0.0)
    size: float = 2.0
    segments: int = 32


@dataclass(frozen=True)
class TopologyEditRequestVO:
    """Request VO for FR-Modeling-003: Topology."""

    object_name: ObjectName | str
    operation: str
    selection_indices: tuple[int, ...] = ()
    offset: float = 0.1
    cuts: int = 1
    segments: int = 1


@dataclass(frozen=True)
class MeshCleanupRequestVO:
    """Request VO for FR-Modeling-004: Mesh Cleanup."""

    object_name: ObjectName | str
    operation: str
    merge_distance: float = 0.001
    sides: int = 0


@dataclass(frozen=True)
class MeshNormalsRequestVO:
    """Request VO for FR-Modeling-005: Normals."""

    object_name: ObjectName | str
    operation: str
    inside: bool = False
    smooth: bool = True
    angle_degrees: float | None = None


@dataclass(frozen=True)
class MeshTransformRequestVO:
    """Request VO for FR-Modeling-006: Mesh Transform."""

    object_name: ObjectName | str
    operation: str
    vector: tuple[float, float, float] = (0.0, 0.0, 0.0)
    origin_type: str = "ORIGIN_GEOMETRY"
    axis: str = "NEGATIVE_X"


@dataclass(frozen=True)
class ObjectTransformRequestVO:
    """Request VO for FR-Modeling-007: Object Transform."""

    object_name: ObjectName | str
    location: tuple[float, float, float] | None = None
    rotation: tuple[float, float, float] | None = None
    scale: tuple[float, float, float] | None = None
    apply_location: bool = False
    apply_rotation: bool = False
    apply_scale: bool = False


@dataclass(frozen=True)
class ModifierRequestVO:
    """Request VO for FR-Modeling-008: Modifier."""

    object_name: ObjectName | str
    modifier_name: str = ""
    modifier_type: str = "SUBSURF"
    parameters: dict[str, Any] = field(default_factory=dict)
    action: str = "add"


@dataclass(frozen=True)
class UvLayoutRequestVO:
    """Request VO for FR-Modeling-009: UV Layout."""

    object_name: ObjectName | str
    uv_layer_name: str = "UVMap"
    method: str = "UNWRAP"
    angle_limit: float = 66.0
    island_margin: float = 0.02


@dataclass(frozen=True)
class VertexAttributeRequestVO:
    """Request VO for FR-Modeling-010: Vertex Attribute.

    ``operation`` is the explicit discriminator the orchestrator uses to
    route to one of the three capability methods.  It mirrors the pattern
    used by ``MeshTransformRequestVO.operation``, ``UvLayoutRequestVO.method``,
    and ``ModifierRequestVO.action``.
    """

    object_name: ObjectName | str
    name: str
    operation: str = ""
    domain: str = "POINT"
    data_type: str = "FLOAT"
    indices: tuple[int, ...] = ()
    weight: float = 1.0


# ─── Response Value Objects ──────────────────────────────────────────────────


@dataclass(frozen=True)
class MeshInspectionVO:
    """Response VO for FR-Modeling-001: Mesh Inspection."""

    object_name: ObjectName | str
    vertex_count: int
    edge_count: int
    polygon_count: int
    triangle_count: int = 0
    bounds_min: tuple[float, float, float] = (0.0, 0.0, 0.0)
    bounds_max: tuple[float, float, float] = (0.0, 0.0, 0.0)
    manifold_edge_count: int = 0
    non_manifold_edge_count: int = 0
    valid: bool = True
    issues: tuple[str, ...] = ()
    message: Prompt | str = ""


@dataclass(frozen=True)
class ModelingCleanupVO:
    """Response VO for FR-Modeling-004: Mesh Cleanup."""

    object_name: ObjectName | str
    operation: str
    changed: bool
    removed_vertices: int = 0
    removed_faces: int = 0
    converted_faces: int = 0
    message: Prompt | str = ""


@dataclass(frozen=True)
class ModelingMutationVO:
    """Response VO for mutating modeling operations."""

    object_name: ObjectName | str
    operation: str
    changed: bool
    vertex_count: int | None = None
    face_count: int | None = None
    message: Prompt | str = ""


ModelingRequestVO = (
    MeshInspectionRequestVO
    | PrimitiveCreationRequestVO
    | TopologyEditRequestVO
    | MeshCleanupRequestVO
    | MeshNormalsRequestVO
    | MeshTransformRequestVO
    | ObjectTransformRequestVO
    | ModifierRequestVO
    | UvLayoutRequestVO
    | VertexAttributeRequestVO
)

ModelingResponseVO = MeshInspectionVO | ModelingCleanupVO | ModelingMutationVO
