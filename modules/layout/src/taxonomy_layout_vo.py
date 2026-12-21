"""Layout taxonomy value objects — request and response VOs for FR-Layout-001..007."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .taxonomy_layout_constant import DEFAULT_INSPECTION_LIMIT

# ─── Request VOs ─────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class SceneInspectionRequestVO:
    """FR-Layout-001: Request VO for scene or object inspection."""

    object_name: str | None = None
    filter_type: str | None = None
    limit: int = DEFAULT_INSPECTION_LIMIT
    include_hidden: bool = False
    detail_level: str = "standard"


@dataclass(frozen=True)
class CollectionHierarchyRequestVO:
    """FR-Layout-002: Request VO for collection hierarchy and object parenting."""

    collection_name: str = ""
    parent_collection: str | None = None
    object_names: tuple[str, ...] = ()
    object_name: str | None = None
    parent_object_name: str | None = None
    hide_viewport: bool | None = None
    hide_render: bool | None = None
    unlink: bool = False


@dataclass(frozen=True)
class AssetPlacementRequestVO:
    """FR-Layout-003: Request VO for placing imported or library-linked assets.

    Vector fields ``location``, ``rotation`` (Euler XYZ radians), and ``scale``
    are 3-tuples ordered ``(X, Y, Z)``.
    """

    asset_ref: str
    instance_name: str | None = None
    collection_name: str | None = None
    location: tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    linked: bool = False


@dataclass(frozen=True)
class ObjectDeletionRequestVO:
    """FR-Layout-004: Request VO for deleting objects and optional orphan data."""

    object_name: str
    purge_data: bool = False
    force: bool = False


@dataclass(frozen=True)
class SceneCleanupRequestVO:
    """FR-Layout-005: Request VO for policy-driven bulk scene cleanup."""

    scope: str = "ORPHANS"
    protected_names: tuple[str, ...] = ()
    dry_run: bool = True
    force: bool = False


@dataclass(frozen=True)
class WorkspaceLayoutRequestVO:
    """FR-Layout-006: Request VO for workspace and screen area layout."""

    workspace_name: str | None = None
    area_index: int = 0
    space_type: str | None = None
    split_direction: str = "VERTICAL"
    split_factor: float = 0.5


@dataclass(frozen=True)
class ViewportNavigationRequestVO:
    """FR-Layout-007: Request VO for 3D viewport shading, framing, and view.

    view_location uses Blender world-space (x, y, z) axis order.
    """

    shading_mode: str | None = None
    view_perspective: str | None = None
    view_location: tuple[float, float, float] | None = None
    view_distance: float | None = None
    frame_target: str | None = None
    view_all: bool = False


# ─── Response VOs ────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class SceneInspectionVO:
    """FR-Layout-001: Response VO for scene inspection."""

    scene_name: str = ""
    unit_scale: float = 1.0
    unit_system: str = "METRIC"
    total_object_count: int = 0
    objects: tuple[dict[str, Any], ...] = ()
    collections: tuple[str, ...] = ()
    active_camera: str | None = None
    success: bool = True
    message: str = ""


@dataclass(frozen=True)
class ObjectInfoVO:
    """FR-Layout-001: Response VO for individual object inspection."""

    name: str
    object_type: str = "MESH"
    location: tuple[float, float, float] = (0.0, 0.0, 0.0)
    rotation: tuple[float, float, float] = (0.0, 0.0, 0.0)
    scale: tuple[float, float, float] = (1.0, 1.0, 1.0)
    dimensions: tuple[float, float, float] = (0.0, 0.0, 0.0)
    world_matrix: tuple[tuple[float, ...], ...] = ()
    parent: str | None = None
    collections: tuple[str, ...] = ()
    visible: bool = True
    success: bool = True
    message: str = ""


@dataclass(frozen=True)
class SceneCleanupVO:
    """FR-Layout-005: Response VO for scene cleanup."""

    scope: str = "ORPHANS"
    dry_run: bool = True
    removed_count: int = 0
    candidate_names: tuple[str, ...] = ()
    preserved_names: tuple[str, ...] = ()
    success: bool = True
    message: str = ""


@dataclass(frozen=True)
class LayoutMutationVO:
    """FR-Layout-002/003/004/006/007: Response VO for layout mutations."""

    changed: bool = True
    target_name: str = ""
    details: dict[str, Any] = field(default_factory=dict)
    success: bool = True
    message: str = ""


LayoutOperationRequest = (
    SceneInspectionRequestVO
    | CollectionHierarchyRequestVO
    | AssetPlacementRequestVO
    | ObjectDeletionRequestVO
    | SceneCleanupRequestVO
    | WorkspaceLayoutRequestVO
    | ViewportNavigationRequestVO
)

LayoutOperationResult = SceneInspectionVO | ObjectInfoVO | SceneCleanupVO | LayoutMutationVO
