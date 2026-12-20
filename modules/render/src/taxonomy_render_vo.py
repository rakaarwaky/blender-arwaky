"""Render taxonomy value objects.

Unified request/response VOs per operation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import NewType

from modules.shared.src.taxonomy_core_vo import (
    DurationMs,
    EnabledFlag,
    FilePath,
    ImageFormat,
    LightStrength,
    MaxImageSize,
    ObjectName,
    Prompt,
    RenderEngine,
    RenderSamples,
    RenderTime,
    RequestId,
    ResolutionX,
    ResolutionY,
    SuccessFlag,
    TaskUuid,
    UseDenoising,
)

from .taxonomy_render_constant import (
    CAMERA_SENSOR_FIT_AUTO,
    DEFAULT_APERTURE,
    DEFAULT_BAKE_MARGIN,
    DEFAULT_BAKE_TYPE,
    DEFAULT_DISPLAY_DEVICE,
    DEFAULT_EXPOSURE,
    DEFAULT_FOCAL_LENGTH,
    DEFAULT_HDRI_ROTATION,
    DEFAULT_HDRI_STRENGTH,
    DEFAULT_LINE_WIDTH,
    DEFAULT_MAX_IMAGE_SIZE,
    DEFAULT_RESOLUTION_PERCENTAGE,
    DEFAULT_RESOLUTION_X,
    DEFAULT_RESOLUTION_Y,
    DEFAULT_SAMPLES,
    DEFAULT_USE_DENOISING,
    DEFAULT_VIEW_TRANSFORM,
    IMAGE_FORMAT_PNG,
    OVERWRITE_POLICY_OVERWRITE,
    OVERWRITE_POLICY_UNIQUE,
    RENDER_ENGINE_CYCLES,
    SHADING_MODE_RENDERED,
    VIEW_ANGLE_ACTIVE_CAMERA,
)

# ─── Render-specific value types ─────────────────────────────
FocalLength = NewType("FocalLength", float)
Aperture = NewType("Aperture", float)
FocusDistance = NewType("FocusDistance", float)
RotationDegrees = NewType("RotationDegrees", float)


# ─── FR-RND-001: Viewport capture ────────────────────────────
@dataclass(frozen=True)
class ViewportCaptureVO:
    """Viewport capture input/output VO."""

    # Input
    output_path: FilePath = field(default_factory=lambda: FilePath(""))
    max_size: MaxImageSize = field(default_factory=lambda: MaxImageSize(DEFAULT_MAX_IMAGE_SIZE))
    view_angle: str = VIEW_ANGLE_ACTIVE_CAMERA
    shading: str = SHADING_MODE_RENDERED
    show_overlays: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    focus_object: ObjectName | None = None
    image_format: ImageFormat = field(default_factory=lambda: ImageFormat(IMAGE_FORMAT_PNG))
    overwrite_policy: str = OVERWRITE_POLICY_UNIQUE
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    artifact_path: FilePath = field(default_factory=lambda: FilePath(""))
    resolved_format: ImageFormat = field(default_factory=lambda: ImageFormat(IMAGE_FORMAT_PNG))
    width: ResolutionX = field(default_factory=lambda: ResolutionX(0))
    height: ResolutionY = field(default_factory=lambda: ResolutionY(0))
    duration_ms: DurationMs = field(default_factory=lambda: DurationMs(0.0))
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


# ─── FR-RND-002: Scene render ────────────────────────────────
@dataclass(frozen=True)
class RenderSceneVO:
    """Scene render input/output VO."""

    # Input
    output_path: FilePath = field(default_factory=lambda: FilePath(""))
    resolution_x: ResolutionX = field(default_factory=lambda: ResolutionX(DEFAULT_RESOLUTION_X))
    resolution_y: ResolutionY = field(default_factory=lambda: ResolutionY(DEFAULT_RESOLUTION_Y))
    samples: RenderSamples = field(default_factory=lambda: RenderSamples(DEFAULT_SAMPLES))
    use_denoising: UseDenoising = field(default_factory=lambda: UseDenoising(DEFAULT_USE_DENOISING))
    render_engine: RenderEngine = field(default_factory=lambda: RenderEngine(RENDER_ENGINE_CYCLES))
    camera_ref: ObjectName | None = None
    overwrite_policy: str = OVERWRITE_POLICY_OVERWRITE
    background: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    artifact_path: FilePath = field(default_factory=lambda: FilePath(""))
    render_time: RenderTime = field(default_factory=lambda: RenderTime(0.0))
    final_resolution_x: ResolutionX = field(default_factory=lambda: ResolutionX(0))
    final_resolution_y: ResolutionY = field(default_factory=lambda: ResolutionY(0))
    engine_used: RenderEngine = field(default_factory=lambda: RenderEngine(RENDER_ENGINE_CYCLES))
    denoising_applied: UseDenoising = field(default_factory=lambda: UseDenoising(False))
    task_ref: TaskUuid | None = None
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


# ─── FR-RND-003: Camera configuration ────────────────────────
@dataclass(frozen=True)
class CameraConfigVO:
    """Camera configuration input/output VO."""

    # Input
    camera_ref: ObjectName | None = None
    focal_length: FocalLength = field(default_factory=lambda: FocalLength(DEFAULT_FOCAL_LENGTH))
    sensor_fit: str = CAMERA_SENSOR_FIT_AUTO
    framing_target: ObjectName | None = None
    set_active: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    depth_of_field_enabled: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    focus_distance: FocusDistance | None = None
    focus_object: ObjectName | None = None
    aperture: Aperture = field(default_factory=lambda: Aperture(DEFAULT_APERTURE))
    create_if_missing: EnabledFlag = field(default_factory=lambda: EnabledFlag(True))
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    resolved_camera_ref: ObjectName = field(default_factory=lambda: ObjectName(""))
    final_focal_length: FocalLength = field(default_factory=lambda: FocalLength(DEFAULT_FOCAL_LENGTH))
    active_status: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    depth_of_field_applied: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


# ─── FR-RND-004: HDRI configuration ──────────────────────────
@dataclass(frozen=True)
class HdriConfigVO:
    """HDRI configuration input/output VO."""

    # Input
    hdri_path: FilePath = field(default_factory=lambda: FilePath(""))
    strength: LightStrength = field(default_factory=lambda: LightStrength(DEFAULT_HDRI_STRENGTH))
    rotation: RotationDegrees = field(default_factory=lambda: RotationDegrees(DEFAULT_HDRI_ROTATION))
    background_visible: EnabledFlag = field(default_factory=lambda: EnabledFlag(True))
    overwrite_policy: str = OVERWRITE_POLICY_OVERWRITE
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    environment_ref: ObjectName = field(default_factory=lambda: ObjectName(""))
    applied_strength: LightStrength = field(default_factory=lambda: LightStrength(0.0))
    applied_rotation: RotationDegrees = field(default_factory=lambda: RotationDegrees(0.0))
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


# ─── Parser metrics VOs ──────────────────────────────────────
@dataclass(frozen=True)
class RenderResultMetricsVO:
    """Parsed render result metrics."""

    artifact_path: FilePath = field(default_factory=lambda: FilePath(""))
    width: ResolutionX = field(default_factory=lambda: ResolutionX(0))
    height: ResolutionY = field(default_factory=lambda: ResolutionY(0))
    render_time: RenderTime = field(default_factory=lambda: RenderTime(0.0))
    engine_used: RenderEngine = field(default_factory=lambda: RenderEngine(RENDER_ENGINE_CYCLES))
    denoising_applied: UseDenoising = field(default_factory=lambda: UseDenoising(False))


@dataclass(frozen=True)
class CameraConfigMetricsVO:
    """Parsed camera configuration metrics."""

    resolved_camera_ref: ObjectName = field(default_factory=lambda: ObjectName(""))
    final_focal_length: FocalLength = field(default_factory=lambda: FocalLength(DEFAULT_FOCAL_LENGTH))
    active_status: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))
    depth_of_field_applied: EnabledFlag = field(default_factory=lambda: EnabledFlag(False))


@dataclass(frozen=True)
class HdriConfigMetricsVO:
    """Parsed HDRI configuration metrics."""

    environment_ref: ObjectName = field(default_factory=lambda: ObjectName(""))
    applied_strength: LightStrength = field(default_factory=lambda: LightStrength(0.0))
    applied_rotation: RotationDegrees = field(default_factory=lambda: RotationDegrees(0.0))


# ─── FR-RND-005: Render settings ─────────────────────────────
@dataclass(frozen=True)
class RenderSettingsVO:
    """Render settings input/output VO."""

    # Input
    engine: RenderEngine = field(default_factory=lambda: RenderEngine(RENDER_ENGINE_CYCLES))
    resolution_x: ResolutionX = field(default_factory=lambda: ResolutionX(DEFAULT_RESOLUTION_X))
    resolution_y: ResolutionY = field(default_factory=lambda: ResolutionY(DEFAULT_RESOLUTION_Y))
    resolution_percentage: int = DEFAULT_RESOLUTION_PERCENTAGE
    file_format: ImageFormat = field(default_factory=lambda: ImageFormat(IMAGE_FORMAT_PNG))
    quality: int = 90
    color_mode: str = "RGBA"
    ffmpeg_format: str | None = None
    ffmpeg_video_codec: str | None = None
    ffmpeg_audio_codec: str | None = None
    gopsize: int | None = None
    constant_rate_factor: str | None = None
    use_raytracing: bool | None = None
    use_shadows: bool | None = None
    taa_samples: int | None = None
    taa_render_samples: int | None = None
    use_stereo_3d: bool = False
    stereo_display_mode: str | None = None
    cycles_preset: str | None = None
    samples: RenderSamples | None = None
    use_transparent: bool | None = None
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    applied_resolution_x: ResolutionX = field(default_factory=lambda: ResolutionX(0))
    applied_resolution_y: ResolutionY = field(default_factory=lambda: ResolutionY(0))
    applied_format: ImageFormat = field(default_factory=lambda: ImageFormat(IMAGE_FORMAT_PNG))
    preset_normalized: bool = False
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


@dataclass(frozen=True)
class RenderSettingsMetricsVO:
    """Parsed render settings metrics."""

    applied_resolution_x: ResolutionX = field(default_factory=lambda: ResolutionX(0))
    applied_resolution_y: ResolutionY = field(default_factory=lambda: ResolutionY(0))
    applied_format: ImageFormat = field(default_factory=lambda: ImageFormat(IMAGE_FORMAT_PNG))
    preset_normalized: bool = False


# ─── FR-RND-006: View layer ──────────────────────────────────
@dataclass(frozen=True)
class ViewLayerVO:
    """View layer configuration input/output VO."""

    # Input
    view_layer_name: str = "ViewLayer"
    passes: tuple[str, ...] = ()
    use_raytraced_shadows: bool | None = None
    use_raytraced_motion_blur: bool | None = None
    use_fast_gi: bool | None = None
    fast_gi_mode: str | None = None
    light_sampling_mode: str | None = None
    exposure: float = DEFAULT_EXPOSURE
    look: str | None = None
    render_engine: str | None = None
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    resolved_layer_ref: str = ""
    applied_passes: tuple[str, ...] = ()
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


@dataclass(frozen=True)
class ViewLayerMetricsVO:
    """Parsed view layer configuration metrics."""

    resolved_layer_ref: str = ""
    applied_passes: tuple[str, ...] = ()


# ─── FR-RND-007: Color management ────────────────────────────
@dataclass(frozen=True)
class ColorManagementVO:
    """Color management configuration input/output VO."""

    # Input
    view_transform: str = DEFAULT_VIEW_TRANSFORM
    look: str | None = None
    display_device: str = DEFAULT_DISPLAY_DEVICE
    display_colorspace: str | None = None
    display_aspect: tuple[float, float] | None = None
    input_colorspace: str | None = None
    sequencer_colorspace: str | None = None
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    applied_view_transform: str = ""
    applied_look: str | None = None
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


@dataclass(frozen=True)
class ColorManagementMetricsVO:
    """Parsed color management metrics."""

    applied_view_transform: str = ""
    applied_look: str | None = None


# ─── FR-RND-008: Bake ────────────────────────────────────────
@dataclass(frozen=True)
class BakeVO:
    """Bake operation input/output VO."""

    # Input
    target_objects: tuple[str, ...] = ()
    bake_type: str = DEFAULT_BAKE_TYPE
    margin: int = DEFAULT_BAKE_MARGIN
    image_name: str = ""
    image_resolution_x: int = 1024
    image_resolution_y: int = 1024
    color_mode: str = "BYTE"
    use_selected_to_active: bool = False
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    baked_image_ref: str = ""
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


@dataclass(frozen=True)
class BakeMetricsVO:
    """Parsed bake operation metrics."""

    baked_image_ref: str = ""


# ─── FR-RND-009: Freestyle ───────────────────────────────────
@dataclass(frozen=True)
class FreestyleVO:
    """Freestyle configuration input/output VO."""

    # Input
    view_layer_name: str = "ViewLayer"
    use_freestyle: bool = True
    modules: tuple[str, ...] = ()
    line_width: float = DEFAULT_LINE_WIDTH
    color: tuple[float, float, float, float] = (0.0, 0.0, 0.0, 1.0)
    stroke_length: float = 0.0
    module_visibility: float = 100.0
    correlation_id: RequestId = field(default_factory=lambda: RequestId(""))

    # Output
    success: SuccessFlag = field(default_factory=lambda: SuccessFlag(False))
    applied_modules: tuple[str, ...] = ()
    error_summary: str | None = None
    message: Prompt = field(default_factory=lambda: Prompt(""))


@dataclass(frozen=True)
class FreestyleMetricsVO:
    """Parsed freestyle configuration metrics."""

    applied_modules: tuple[str, ...] = ()
