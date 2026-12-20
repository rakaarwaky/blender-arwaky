"""Sculpting taxonomy events."""

from __future__ import annotations

from dataclasses import dataclass

from .taxonomy_sculpting_vo import SymmetryAxes


@dataclass(frozen=True)
class SculptingModeUpdatedEvent:
    """Emitted when sculpt mode, symmetry, or pivot is updated (sculpting.mode.updated)."""

    event_name: str = "sculpting.mode.updated"
    object_name: str = ""
    operation: str = ""
    sculpt_mode_active: bool = False
    symmetry_axes: SymmetryAxes = SymmetryAxes((False, False, False))
    correlation_id: str = ""


@dataclass(frozen=True)
class SculptingStrokeAppliedEvent:
    """Emitted when a brush stroke or mesh/cloth filter completes (sculpting.stroke.applied)."""

    event_name: str = "sculpting.stroke.applied"
    object_name: str = ""
    operation: str = ""
    changed: bool = False
    correlation_id: str = ""


@dataclass(frozen=True)
class DyntopoUpdatedEvent:
    """Emitted when Dyntopo settings or flood fill completes (sculpting.dyntopo.updated)."""

    event_name: str = "sculpting.dyntopo.updated"
    object_name: str = ""
    enabled: bool = False
    detail_size: float = 12.0
    correlation_id: str = ""


@dataclass(frozen=True)
class SculptRemeshCompletedEvent:
    """Emitted when multires or remesh completes (sculpting.remesh.completed)."""

    event_name: str = "sculpting.remesh.completed"
    object_name: str = ""
    operation: str = ""
    vertex_count: int = 0
    face_count: int = 0
    correlation_id: str = ""


@dataclass(frozen=True)
class SculptMaskUpdatedEvent:
    """Emitted when sculpt mask operation completes (sculpting.mask.updated)."""

    event_name: str = "sculpting.mask.updated"
    object_name: str = ""
    operation: str = ""
    extracted_object_name: str | None = None
    correlation_id: str = ""


@dataclass(frozen=True)
class FaceSetUpdatedEvent:
    """Emitted when face set operation completes (sculpting.face_set.updated)."""

    event_name: str = "sculpting.face_set.updated"
    object_name: str = ""
    operation: str = ""
    extracted_object_name: str | None = None
    correlation_id: str = ""
