"""Animation taxonomy errors."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import NewType

from modules.shared.src.taxonomy_core_vo import Prompt

AnimationErrorDetails = NewType("AnimationErrorDetails", tuple[Prompt, ...])


class AnimationErrorCategory(str, Enum):
    """Stable animation domain error categories."""

    VALIDATION = "validation"
    MISSING_REF = "missing_ref"
    GATEWAY = "gateway"
    BOUNDS = "bounds"
    NLA = "nla"
    IMPORT = "import"


@dataclass(frozen=True)
class AnimationError:
    """Immutable animation domain error."""

    category: AnimationErrorCategory
    message: Prompt
    retryable: bool = False
    details: AnimationErrorDetails = AnimationErrorDetails(())

    def to_prompt(self) -> Prompt:
        """Render error as a structured prompt string."""
        return Prompt(f"[{self.category.value}] {self.message}")
