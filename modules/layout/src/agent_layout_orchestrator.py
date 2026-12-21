"""Agent: Layout orchestrator implementing ILayoutAggregate.

Orchestration only:
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from .contract_layout_aggregate import ILayoutAggregate
from .contract_layout_protocol import (
    ILayoutCleanupProtocol,
    ILayoutCollectionProtocol,
    ILayoutDeletionProtocol,
    ILayoutInspectionProtocol,
    ILayoutPlacementProtocol,
    ILayoutViewportProtocol,
    ILayoutWorkspaceProtocol,
)
from .taxonomy_layout_vo import (
    AssetPlacementRequestVO,
    CollectionHierarchyRequestVO,
    LayoutMutationVO,
    LayoutOperationRequest,
    LayoutOperationResult,
    ObjectDeletionRequestVO,
    ObjectInfoVO,
    SceneCleanupRequestVO,
    SceneCleanupVO,
    SceneInspectionRequestVO,
    SceneInspectionVO,
    ViewportNavigationRequestVO,
    WorkspaceLayoutRequestVO,
)


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutOrchestrator(ILayoutAggregate):
    """Coordinates all 7 layout capability protocols through ILayoutAggregate."""

    def __init__(
        self,
        inspection: ILayoutInspectionProtocol,
        collection: ILayoutCollectionProtocol,
        placement: ILayoutPlacementProtocol,
        deletion: ILayoutDeletionProtocol,
        cleanup: ILayoutCleanupProtocol,
        workspace: ILayoutWorkspaceProtocol,
        viewport: ILayoutViewportProtocol,
    ) -> None:
        self._inspection = inspection
        self._collection = collection
        self._placement = placement
        self._deletion = deletion
        self._cleanup = cleanup
        self._workspace = workspace
        self._viewport = viewport

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def execute(self, request: LayoutOperationRequest) -> LayoutOperationResult:
        """Dispatch one layout operation by request VO type.

        Prefer the explicit typed methods (``create_collection``, ``set_parent``,
        ``link_to_collection``, etc.) as the primary public API. When calling
        ``execute()`` directly, disambiguation follows field precedence:
        - ``SceneInspectionRequestVO``: ``object_name`` -> ``get_object_info``, else ``get_scene_info``.
        - ``CollectionHierarchyRequestVO``: see ``_dispatch_collection``.
        - ``WorkspaceLayoutRequestVO``: ``space_type`` -> ``set_area_space``,
          ``workspace_name`` -> ``set_workspace``, else ``split_area``.
        - ``ViewportNavigationRequestVO``: ``shading_mode`` -> ``set_viewport_shading``,
          ``frame_target`` or ``view_all`` -> ``frame_viewport``, else ``set_viewport_view``.
        """
        if isinstance(request, SceneInspectionRequestVO):
            if request.object_name:
                return await self.get_object_info(request)
            return await self.get_scene_info(request)
        if isinstance(request, CollectionHierarchyRequestVO):
            return await self._dispatch_collection(request)
        if isinstance(request, AssetPlacementRequestVO):
            return await self.place_asset(request)
        if isinstance(request, ObjectDeletionRequestVO):
            return await self.delete_object(request)
        if isinstance(request, SceneCleanupRequestVO):
            return await self.cleanup_scene(request)
        if isinstance(request, WorkspaceLayoutRequestVO):
            if request.space_type:
                return await self.set_area_space(request)
            if request.workspace_name:
                return await self.set_workspace(request)
            return await self.split_area(request)
        if isinstance(request, ViewportNavigationRequestVO):
            if request.shading_mode:
                return await self.set_viewport_shading(request)
            if request.frame_target or request.view_all:
                return await self.frame_viewport(request)
            return await self.set_viewport_view(request)
        raise ValueError(f"Unsupported layout request: {type(request).__name__}")

    async def get_scene_info(self, request: SceneInspectionRequestVO) -> SceneInspectionVO:
        return await self._inspection.get_scene_info(request)

    async def get_object_info(self, request: SceneInspectionRequestVO) -> ObjectInfoVO:
        return await self._inspection.get_object_info(request)

    async def create_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        return await self._collection.create_collection(request)

    async def link_to_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        return await self._collection.link_to_collection(request)

    async def set_parent(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        return await self._collection.set_parent(request)

    async def set_collection_visibility(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        return await self._collection.set_collection_visibility(request)

    async def place_asset(self, request: AssetPlacementRequestVO) -> LayoutMutationVO:
        return await self._placement.place_asset(request)

    async def delete_object(self, request: ObjectDeletionRequestVO) -> LayoutMutationVO:
        return await self._deletion.delete_object(request)

    async def cleanup_scene(self, request: SceneCleanupRequestVO) -> SceneCleanupVO:
        return await self._cleanup.cleanup_scene(request)

    async def set_workspace(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        return await self._workspace.set_workspace(request)

    async def set_area_space(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        return await self._workspace.set_area_space(request)

    async def split_area(self, request: WorkspaceLayoutRequestVO) -> LayoutMutationVO:
        return await self._workspace.split_area(request)

    async def set_viewport_shading(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        return await self._viewport.set_viewport_shading(request)

    async def frame_viewport(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        return await self._viewport.frame_viewport(request)

    async def set_viewport_view(self, request: ViewportNavigationRequestVO) -> LayoutMutationVO:
        return await self._viewport.set_viewport_view(request)

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _dispatch_collection(self, request: CollectionHierarchyRequestVO) -> LayoutMutationVO:
        """Disambiguate CollectionHierarchyRequestVO by optional field precedence.

        Precedence order:
        1. ``hide_viewport`` or ``hide_render`` is not None -> ``set_collection_visibility``
        2. ``parent_object_name`` is not None (or ``object_name`` without ``collection_name``) -> ``set_parent``
        3. ``object_names`` non-empty or ``unlink`` is True -> ``link_to_collection``
        4. Fallback -> ``create_collection``
        """
        if request.hide_viewport is not None or request.hide_render is not None:
            return await self.set_collection_visibility(request)
        if request.parent_object_name is not None or (request.object_name and not request.collection_name):
            return await self.set_parent(request)
        if request.object_names or request.unlink:
            return await self.link_to_collection(request)
        return await self.create_collection(request)

    def __repr__(self) -> str:
        return "LayoutOrchestrator()"
