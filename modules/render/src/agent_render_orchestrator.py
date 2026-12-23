"""Agent: Render feature orchestrator.

Coordinates render capabilities through contracts only.

Agent layer:
- orchestration only
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from modules.render.src.contract_render_aggregate import IRenderAggregate
from modules.render.src.contract_render_protocol import (
    IRenderBakeProtocol,
    IRenderCameraConfigProtocol,
    IRenderColorManagementProtocol,
    IRenderFreestyleProtocol,
    IRenderHdriConfigProtocol,
    IRenderSceneImageProtocol,
    IRenderSettingsProtocol,
    IRenderViewLayerProtocol,
    IRenderViewportCaptureProtocol,
)
from modules.render.src.taxonomy_render_vo import (
    BakeVO,
    CameraConfigVO,
    ColorManagementVO,
    FreestyleVO,
    HdriConfigVO,
    RenderSceneVO,
    RenderSettingsVO,
    ViewLayerVO,
    ViewportCaptureVO,
)


class RenderOrchestrator(IRenderAggregate):
    """Orchestrates render capabilities."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        viewport_capture: IRenderViewportCaptureProtocol,
        scene_image: IRenderSceneImageProtocol,
        camera_config: IRenderCameraConfigProtocol,
        hdri_config: IRenderHdriConfigProtocol,
        render_settings: IRenderSettingsProtocol,
        view_layer: IRenderViewLayerProtocol,
        color_management: IRenderColorManagementProtocol,
        bake: IRenderBakeProtocol,
        freestyle: IRenderFreestyleProtocol,
    ) -> None:
        self._viewport_capture = viewport_capture
        self._scene_image = scene_image
        self._camera_config = camera_config
        self._hdri_config = hdri_config
        self._render_settings = render_settings
        self._view_layer = view_layer
        self._color_management = color_management
        self._bake = bake
        self._freestyle = freestyle

    # ─── Block 2: Module Contract ───
    async def capture_viewport(self, request: ViewportCaptureVO) -> ViewportCaptureVO:
        """FR-RND-001: delegate to viewport capture capability."""
        return await self._viewport_capture.capture_viewport(request)

    async def render_scene(self, request: RenderSceneVO) -> RenderSceneVO:
        """FR-RND-002: delegate to scene render capability."""
        return await self._scene_image.render_scene(request)

    async def configure_camera(self, request: CameraConfigVO) -> CameraConfigVO:
        """FR-RND-003: delegate to camera configuration capability."""
        return await self._camera_config.configure_camera(request)

    async def configure_hdri(self, request: HdriConfigVO) -> HdriConfigVO:
        """FR-RND-004: delegate to HDRI configuration capability."""
        return await self._hdri_config.configure_hdri(request)

    async def configure_render_settings(self, request: RenderSettingsVO) -> RenderSettingsVO:
        """FR-RND-005: delegate to render settings capability."""
        return await self._render_settings.configure_render_settings(request)

    async def configure_view_layer(self, request: ViewLayerVO) -> ViewLayerVO:
        """FR-RND-006: delegate to view layer capability."""
        return await self._view_layer.configure_view_layer(request)

    async def configure_color_management(self, request: ColorManagementVO) -> ColorManagementVO:
        """FR-RND-007: delegate to color management capability."""
        return await self._color_management.configure_color_management(request)

    async def bake_objects(self, request: BakeVO) -> BakeVO:
        """FR-RND-008: delegate to bake capability."""
        return await self._bake.bake_objects(request)

    async def configure_freestyle(self, request: FreestyleVO) -> FreestyleVO:
        """FR-RND-009: delegate to Freestyle capability."""
        return await self._freestyle.configure_freestyle(request)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "RenderOrchestrator()"
