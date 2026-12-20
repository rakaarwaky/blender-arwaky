"""VSE value objects shared across AES layers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class SequenceStripVO:
    name: str
    strip_type: str
    channel: int
    frame_start: int
    frame_final: int
    filepath: str | None = None


@dataclass(frozen=True)
class SequenceStateVO:
    sequence_present: bool
    strips: tuple[SequenceStripVO, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class SequenceMutationVO:
    changed: bool
    strip_name: str | None = None
    strip_type: str | None = None
    output_path: str | None = None
    frame_start: int | None = None
    frame_end: int | None = None
    message: str = ""
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VseStripRequestVO:
    """FR-Vse-001: Strip & channel inspection, creation, removal, and channel config."""

    strip_type: str = "COLOR"
    strip_name: str = ""
    filepath: str | None = None
    channel: int = 1
    frame_start: int = 1
    frame_end: int | None = None
    lock: bool | None = None
    mute: bool | None = None
    channel_name: str | None = None
    limit: int = 100
    scene_name: str | None = None
    mask_name: str | None = None


@dataclass(frozen=True)
class VseTimelineRequestVO:
    """FR-Vse-002: Timeline editing, cuts, slips, swaps, gaps, and meta-strips."""

    operation: str
    strip_names: tuple[str, ...] = field(default_factory=tuple)
    frame: int | None = None
    offset: int = 0
    split_mode: str = "SOFT"
    meta_name: str | None = None


@dataclass(frozen=True)
class VseEffectRequestVO:
    """FR-Vse-003: Transition/effect strips, strip modifiers, and fades."""

    effect_type: str | None = None
    modifier_type: str | None = None
    modifier_action: str = "add"
    modifier_name: str | None = None
    target_strips: tuple[str, ...] = field(default_factory=tuple)
    channel: int = 2
    frame_start: int | None = None
    frame_end: int | None = None
    fade_type: str = "IN_OUT"
    fade_duration: int = 12
    node_group_name: str | None = None
    mask_name: str | None = None
    parameters: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VseRetimingRequestVO:
    """FR-Vse-004: Non-linear strip retiming keys, speed segments, and freeze frames."""

    strip_name: str
    operation: str = "set_speed"
    frame: int | None = None
    speed: float = 1.0
    duration: int = 10


@dataclass(frozen=True)
class VseTextRequestVO:
    """FR-Vse-005: Text overlay strips, typography, alignment, and subtitle export."""

    strip_name: str = "Text"
    text: str = ""
    channel: int = 1
    frame_start: int = 1
    frame_end: int = 100
    font_size: int = 64
    color: tuple[float, float, float, float] | None = None
    shadow_color: tuple[float, float, float, float] | None = None
    box_color: tuple[float, float, float, float] | None = None
    location: tuple[float, float] | None = None
    align_x: str | None = None
    align_y: str | None = None
    wrap_width: float | None = None
    output_path: str | None = None


@dataclass(frozen=True)
class VseProxyRequestVO:
    """FR-Vse-006: VSE strip proxies, timecode indices, and sequencer cache."""

    strip_name: str | None = None
    sizes: tuple[int, ...] = (25, 50)
    quality: int = 90
    timecode: str = "RECORD_RUN"
    enabled: bool = True
    use_prefetch: bool | None = None
    use_cache_raw: bool | None = None
    use_cache_preprocessed: bool | None = None
    use_cache_composite: bool | None = None
    use_cache_final: bool | None = None
    cache_memory_limit_mb: int | None = None


@dataclass(frozen=True)
class VseRenderRequestVO:
    """FR-Vse-007: VSE timeline rendering and render size matching."""

    output_path: str = ""
    frame_start: int | None = None
    frame_end: int | None = None
    match_render_size: bool = False
    strip_name: str | None = None
