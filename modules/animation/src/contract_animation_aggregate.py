"""Contract: Animation aggregate facade.

Single dispatch entry point over the animation feature.
Agent implements this aggregate. Surface layers depend on this facade.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_animation_vo import (
    AnimationOperationRequest,
    AnimationOperationResult,
)


class IAnimationAggregate(ABC):
    """Aggregate facade for animation operations in Blender."""

    @abstractmethod
    async def execute(self, request: AnimationOperationRequest) -> AnimationOperationResult:
        """Dispatch one animation operation by request VO type."""
        ...
