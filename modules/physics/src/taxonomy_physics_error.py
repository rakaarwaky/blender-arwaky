"""Physics domain error taxonomy."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from modules.physics.src.taxonomy_physics_constant import MIN_FRAME


class PhysicsErrorCategory(str, Enum):
    VALIDATION = "validation_error"
    NOT_FOUND = "not_found"
    GATEWAY = "gateway_error"


@dataclass(frozen=True)
class PhysicsError:
    category: PhysicsErrorCategory
    message: str
    detail: str = ""
    min_frame: int = MIN_FRAME
