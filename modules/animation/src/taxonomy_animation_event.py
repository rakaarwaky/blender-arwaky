"""Animation taxonomy events."""

from __future__ import annotations

from dataclasses import dataclass

from modules.shared.src.taxonomy_core_vo import Prompt, RequestId, SuccessFlag

from .taxonomy_animation_error import AnimationErrorCategory


@dataclass(frozen=True)
class AnimationStateInspectedEvent:
    """Emitted when animation state is inspected (FR-Animation-001)."""

    correlation_id: RequestId
    object_name: str
    curve_count: int
    success: SuccessFlag


@dataclass(frozen=True)
class AnimationKeyframeInsertedEvent:
    """Emitted when a keyframe is inserted (FR-Animation-002)."""

    correlation_id: RequestId
    object_name: str
    data_path: str
    frame: int
    success: SuccessFlag


@dataclass(frozen=True)
class AnimationTimelineUpdatedEvent:
    """Emitted when scene timeline bounds are updated (FR-Animation-003)."""

    correlation_id: RequestId
    frame_start: int
    frame_end: int
    current_frame: int
    success: SuccessFlag


@dataclass(frozen=True)
class NlaUpdatedEvent:
    """Emitted when NLA tracks or strips are updated (FR-Animation-004)."""

    correlation_id: RequestId
    armature_name: str
    track_name: str
    strip_name: str | None
    success: SuccessFlag


@dataclass(frozen=True)
class NlaLayerUpdatedEvent:
    """Emitted when NLA layer or mask is updated (FR-Animation-005)."""

    correlation_id: RequestId
    armature_name: str
    track_name: str
    success: SuccessFlag


@dataclass(frozen=True)
class NlaBakedEvent:
    """Emitted when NLA assembly is baked or validated (FR-Animation-006)."""

    correlation_id: RequestId
    armature_name: str
    output_action: str | None
    success: SuccessFlag


@dataclass(frozen=True)
class AnimationFailedEvent:
    """Emitted when an animation operation fails."""

    correlation_id: RequestId
    error_category: AnimationErrorCategory
    message: Prompt
    success: SuccessFlag = SuccessFlag(False)
