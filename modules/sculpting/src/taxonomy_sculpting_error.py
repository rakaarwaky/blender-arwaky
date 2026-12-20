"""Sculpting taxonomy errors."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from modules.shared.src.taxonomy_core_vo import Prompt


class SculptingErrorCategory(str, Enum):
    """Stable sculpting error categories."""

    VALIDATION = "validation"
    OBJECT_NOT_MESH = "object_not_mesh"
    GATEWAY_FAILURE = "gateway_failure"
    EXECUTION = "execution"


@dataclass(frozen=True)
class SculptingError:
    """Immutable sculpting domain error."""

    category: SculptingErrorCategory
    message: Prompt
    retryable: bool = False

    def to_prompt(self) -> Prompt:
        """Render error as prompt/message."""
        return Prompt(f"[{self.category.value}] {self.message}")
