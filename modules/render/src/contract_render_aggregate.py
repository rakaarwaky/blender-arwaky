"""Render domain contract: render aggregate.

FR-RND-001: viewport capture
FR-RND-002: scene rendering
FR-RND-003: camera configuration
FR-RND-004: HDRI lighting configuration

Agent implements this aggregate.
Surface layers depend on this facade.
"""

from __future__ import annotations

from .contract_render_protocol import (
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


class IRenderAggregate(
    IRenderViewportCaptureProtocol,
    IRenderSceneImageProtocol,
    IRenderCameraConfigProtocol,
    IRenderHdriConfigProtocol,
    IRenderSettingsProtocol,
    IRenderViewLayerProtocol,
    IRenderColorManagementProtocol,
    IRenderBakeProtocol,
    IRenderFreestyleProtocol,
):
    """Facade for render feature behavior."""


# Aggregate-level aliases: canonical request/result VOs exposed at the facade.
RenderSceneRequest = RenderSceneVO
ViewportCaptureRequest = ViewportCaptureVO
CameraConfigRequest = CameraConfigVO
HdriConfigRequest = HdriConfigVO
RenderSettingsRequest = RenderSettingsVO
ViewLayerRequest = ViewLayerVO
ColorManagementRequest = ColorManagementVO
BakeRequest = BakeVO
FreestyleRequest = FreestyleVO
