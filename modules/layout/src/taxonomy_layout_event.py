"""Layout taxonomy domain events."""

from __future__ import annotations

from dataclasses import dataclass

from .taxonomy_layout_constant import DEFAULT_CLEANUP_SCOPE


@dataclass(frozen=True)
class SceneInspectedEvent:
    """Emitted when scene or object inspection completes (FR-Layout-001)."""

    event_type: str = "layout.scene.inspected"
    scene_name: str = ""
    object_count: int = 0


@dataclass(frozen=True)
class CollectionUpdatedEvent:
    """Emitted when collection hierarchy or parenting changes (FR-Layout-002)."""

    event_type: str = "layout.collection.updated"
    target_name: str = ""


@dataclass(frozen=True)
class AssetPlacedEvent:
    """Emitted when an asset is placed in the scene (FR-Layout-003)."""

    event_type: str = "layout.asset.placed"
    target_name: str = ""


@dataclass(frozen=True)
class ObjectDeletedEvent:
    """Emitted when an object is deleted from the scene (FR-Layout-004)."""

    event_type: str = "layout.object.deleted"
    target_name: str = ""


@dataclass(frozen=True)
class SceneCleanedEvent:
    """Emitted when scene cleanup completes (FR-Layout-005)."""

    event_type: str = "layout.scene.cleaned"
    scope: str = DEFAULT_CLEANUP_SCOPE
    removed_count: int = 0
    dry_run: bool = True


@dataclass(frozen=True)
class WorkspaceUpdatedEvent:
    """Emitted when workspace or screen area layout changes (FR-Layout-006)."""

    event_type: str = "layout.workspace.updated"
    workspace_name: str = ""


@dataclass(frozen=True)
class ViewportUpdatedEvent:
    """Emitted when 3D viewport navigation or shading changes (FR-Layout-007)."""

    event_type: str = "layout.viewport.updated"
    shading_mode: str = ""
