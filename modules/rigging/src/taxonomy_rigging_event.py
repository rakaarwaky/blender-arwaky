"""Rigging domain event definitions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from modules.shared.src.taxonomy_core_vo import ObjectName, SuccessFlag

RIGGING_ARMATURE_MUTATED: Final[str] = "rigging.armature.mutated"
RIGGING_BONE_COLLECTION_UPDATED: Final[str] = "rigging.bone_collection.updated"
RIGGING_POSE_UPDATED: Final[str] = "rigging.pose.updated"
RIGGING_CONSTRAINT_CONFIGURED: Final[str] = "rigging.constraint.configured"
RIGGING_SHAPE_KEY_CONFIGURED: Final[str] = "rigging.shape_key.configured"
RIGGING_DEFORMATION_UPDATED: Final[str] = "rigging.deformation.updated"


@dataclass(frozen=True)
class RiggingDomainEvent:
    """Structured domain event emitted after rigging operations."""

    event_name: str
    object_name: ObjectName | str | None
    operation: str
    changed: SuccessFlag | bool
