"""Layout domain contracts: protocol ABCs for FR-Layout-001..007."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_layout_vo import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    LayoutMutationVO,
    ObjectDeletionRequestVO,
    ObjectInfoVO,
    SceneCleanupRequestVO,
    SceneCleanupVO,
    SceneInspectionRequestVO,
    SceneInspectionVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
)


class ILayoutInspectionProtocol(ABC):
    """FR-Layout-001: Scene and object inspection protocol."""

    @abstractmethod
    async def get_scene_info(self, request: SceneInspectionRequestVO) -> SceneInspectionVO:
        """Inspect active scene hierarchy and bounded object inventory."""
        ...

    @abstractmethod
    async def get_object_info(self, request: SceneInspectionRequestVO) -> ObjectInfoVO:
        """Inspect individual object metadata."""
        ...


class ILayoutCollectionProtocol(ABC):
    """FR-Layout-002: Collection hierarchy and parenting protocol."""

    @abstractmethod
    async def create_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Create a named collection and link it to scene or parent collection."""
        ...

    @abstractmethod
    async def link_to_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Link or unlink objects to a target collection."""
        ...

    @abstractmethod
    async def set_parent(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Set object parent-child relationship with cycle prevention."""
        ...

    @abstractmethod
    async def set_collection_visibility(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Toggle collection viewport and render visibility."""
        ...


class ILayoutPlacementProtocol(ABC):
    """FR-Layout-003: Asset placement protocol."""

    @abstractmethod
    async def place_asset(self, request: AssetPlacementRequestVO) -> LayoutMutationVO:
        """Place an asset or linked duplicate into the scene."""
        ...


class ILayoutDeletionProtocol(ABC):
    """FR-Layout-004: Object deletion protocol."""

    @abstractmethod
    async def delete_object(self, request: ObjectDeletionRequestVO) -> LayoutMutationVO:
        """Safely delete an object and optionally purge orphan data."""
        ...


class ILayoutCleanupProtocol(ABC):
    """FR-Layout-005: Scene cleanup protocol."""

    @abstractmethod
    async def cleanup_scene(self, request: SceneCleanupRequestVO) -> SceneCleanupVO:
        """Execute policy-driven bulk cleanup or dry-run preview."""
        ...


class ILayoutWorkspaceProtocol(ABC):
    """FR-Layout-006: Workspace and screen layout protocol."""

    @abstractmethod
    async def set_workspace(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Switch active Blender workspace."""
        ...

    @abstractmethod
    async def set_area_space(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Configure screen area editor space type."""
        ...

    @abstractmethod
    async def split_area(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        """Split a screen area along a direction and factor."""
        ...


class ILayoutViewportProtocol(ABC):
    """FR-Layout-007: 3D viewport navigation protocol."""

    @abstractmethod
    async def set_viewport_shading(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Set 3D viewport shading mode."""
        ...

    @abstractmethod
    async def frame_viewport(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Frame selected object or all objects in 3D viewport."""
        ...

    @abstractmethod
    async def set_viewport_view(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        """Set 3D viewport perspective, view location, and view distance."""
        ...
