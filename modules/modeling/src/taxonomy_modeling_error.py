"""Modeling taxonomy errors."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from modules.shared.src.taxonomy_core_vo import Prompt

from .taxonomy_modeling_constant import EVENT_MESH_INSPECTED


class ModelingErrorCategory(str, Enum):
    """Stable modeling error categories."""

    VALIDATION = "validation"
    OBJECT_NOT_FOUND = "object_not_found"
    INVALID_OBJECT_TYPE = "invalid_object_type"
    BOUNDS_EXCEEDED = "bounds_exceeded"
    GATEWAY_FAILURE = "gateway_failure"


@dataclass(frozen=True)
class ModelingError:
    """Immutable modeling domain error."""

    category: ModelingErrorCategory
    message: Prompt | str
    event_context: str = EVENT_MESH_INSPECTED

    def to_prompt(self) -> Prompt:
        """Render error as a formatted prompt string."""
        return Prompt(f"[{self.category.value}] {self.message}")
