"""Render taxonomy events."""

from __future__ import annotations

from dataclasses import dataclass

from modules.shared.src.taxonomy_core_vo import (
    DurationMs,
    EnabledFlag,
    FilePath,
    ImageFormat,
    LightStrength,
    ObjectName,
    Prompt,
    RenderEngine,
    RenderTime,
    RequestId,
    ResolutionX,
    ResolutionY,
    SuccessFlag,
    TaskUuid,
    UseDenoising,
)

from .taxonomy_render_error import RenderErrorCategory
from .taxonomy_render_vo import FocalLength, RotationDegrees


@dataclass(frozen=True)
class ViewportCapturedEvent:
    """Emitted when viewport capture completes."""

    correlation_id: RequestId
    success: SuccessFlag
    artifact_path: FilePath
    image_format: ImageFormat
    width: ResolutionX
    height: ResolutionY
    duration_ms: DurationMs
    message: Prompt


@dataclass(frozen=True)
class SceneRenderCompletedEvent:
    """Emitted when scene render completes."""

    correlation_id: RequestId
    success: SuccessFlag
    artifact_path: FilePath
    render_time: RenderTime
    final_resolution_x: ResolutionX
    final_resolution_y: ResolutionY
    engine_used: RenderEngine
    denoising_applied: UseDenoising
    task_ref: TaskUuid | None
    message: Prompt


@dataclass(frozen=True)
class SceneRenderFailedEvent:
    """Emitted when scene render fails."""

    correlation_id: RequestId
    success: SuccessFlag
    error_category: RenderErrorCategory
    phase: str
    message: Prompt


@dataclass(frozen=True)
class RenderSubmittedToBackgroundEvent:
    """Emitted when render is submitted to background job."""

    correlation_id: RequestId
    success: SuccessFlag
    task_ref: TaskUuid
    message: Prompt


@dataclass(frozen=True)
class CameraConfiguredEvent:
    """Emitted when camera configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    camera_ref: ObjectName
    focal_length: FocalLength
    active_status: EnabledFlag
    depth_of_field_applied: EnabledFlag
    message: Prompt


@dataclass(frozen=True)
class HdriLightingConfiguredEvent:
    """Emitted when HDRI lighting configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    environment_ref: ObjectName
    strength: LightStrength
    rotation: RotationDegrees
    message: Prompt


@dataclass(frozen=True)
class RenderSettingsConfiguredEvent:
    """Emitted when render settings configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    applied_resolution_x: ResolutionX
    applied_resolution_y: ResolutionY
    applied_format: ImageFormat
    preset_normalized: bool
    message: Prompt


@dataclass(frozen=True)
class ViewLayerConfiguredEvent:
    """Emitted when view layer configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    resolved_layer_ref: str
    applied_passes: tuple[str, ...]
    message: Prompt


@dataclass(frozen=True)
class ColorManagementConfiguredEvent:
    """Emitted when color management configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    applied_view_transform: str
    applied_look: str | None
    message: Prompt


@dataclass(frozen=True)
class BakeCompletedEvent:
    """Emitted when bake operation completes."""

    correlation_id: RequestId
    success: SuccessFlag
    baked_image_ref: str
    message: Prompt


@dataclass(frozen=True)
class FreestyleConfiguredEvent:
    """Emitted when Freestyle configuration completes."""

    correlation_id: RequestId
    success: SuccessFlag
    applied_modules: tuple[str, ...]
    message: Prompt
