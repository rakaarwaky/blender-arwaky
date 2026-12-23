"""Contract: Shading aggregate facade."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_shading_vo import (
    ShadingOperationRequest,
    ShadingOperationResult,
)


class IShadingAggregate(ABC):
    """Single dispatch entry point over the shading feature."""

    @abstractmethod
    async def execute(self, request: ShadingOperationRequest) -> ShadingOperationResult:
        """Dispatch one shading operation by the request VO type."""
        ...
