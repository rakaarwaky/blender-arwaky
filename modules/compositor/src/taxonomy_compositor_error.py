"""Compositor taxonomy — domain error categories and types."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import NewType

from modules.shared.src.taxonomy_core_vo import Prompt

CompositorErrorDetails = NewType("CompositorErrorDetails", tuple[Prompt, ...])


class CompositorErrorCategory(str, Enum):
    """Stable compositor error categories."""

    VALIDATION = "validation"
    NODE_NOT_FOUND = "node_not_found"
    SOCKET_NOT_FOUND = "socket_not_found"
    DATABLOCK_NOT_FOUND = "datablock_not_found"
    PATH_ERROR = "path_error"
    EXECUTION = "execution"


@dataclass(frozen=True)
class CompositorError:
    """Immutable compositor domain error."""

    category: CompositorErrorCategory
    message: Prompt
    retryable: bool = False
    details: CompositorErrorDetails = CompositorErrorDetails(())

    def to_prompt(self) -> Prompt:
        """Render error as a structured prompt string."""
        return Prompt(f"[{self.category.value}] {self.message}")
