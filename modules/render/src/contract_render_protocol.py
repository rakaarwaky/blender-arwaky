"""Render domain contract: protocol interfaces (ABCs).

Merged from:
- contract_render_camera_config_protocol (FR-RND-003: Configure camera)
- contract_render_hdri_config_protocol (FR-RND-004: Configure HDRI lighting)
- contract_render_scene_image_protocol (FR-RND-002: Render scene image)
- contract_render_viewport_capture_protocol (FR-RND-001: Capture viewport screenshot)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_render_vo import (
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


class IRenderCameraConfigProtocol(ABC):
    @abstractmethod
    async def configure_camera(self, request: CameraConfigVO) -> CameraConfigVO: ...


class IRenderHdriConfigProtocol(ABC):
    @abstractmethod
    async def configure_hdri(self, request: HdriConfigVO) -> HdriConfigVO: ...


class IRenderSceneImageProtocol(ABC):
    @abstractmethod
    async def render_scene(self, request: RenderSceneVO) -> RenderSceneVO: ...


class IRenderViewportCaptureProtocol(ABC):
    @abstractmethod
    async def capture_viewport(self, request: ViewportCaptureVO) -> ViewportCaptureVO: ...


class IRenderSettingsProtocol(ABC):
    @abstractmethod
    async def configure_render_settings(self, request: RenderSettingsVO) -> RenderSettingsVO: ...


class IRenderViewLayerProtocol(ABC):
    @abstractmethod
    async def configure_view_layer(self, request: ViewLayerVO) -> ViewLayerVO: ...


class IRenderColorManagementProtocol(ABC):
    @abstractmethod
    async def configure_color_management(self, request: ColorManagementVO) -> ColorManagementVO: ...


class IRenderBakeProtocol(ABC):
    @abstractmethod
    async def bake_objects(self, request: BakeVO) -> BakeVO: ...


class IRenderFreestyleProtocol(ABC):
    @abstractmethod
    async def configure_freestyle(self, request: FreestyleVO) -> FreestyleVO: ...
