"""Layout domain contract: aggregate facade."""

from __future__ import annotations

from abc import abstractmethod

from .contract_layout_protocol import (
    ILayoutCleanupProtocol,
    ILayoutCollectionProtocol,
    ILayoutDeletionProtocol,
    ILayoutInspectionProtocol,
    ILayoutPlacementProtocol,
    ILayoutViewportProtocol,
    ILayoutWorkspaceProtocol,
)
from .taxonomy_layout_vo import LayoutOperationRequest, LayoutOperationResult


class ILayoutAggregate(
    ILayoutInspectionProtocol,
    ILayoutCollectionProtocol,
    ILayoutPlacementProtocol,
    ILayoutDeletionProtocol,
    ILayoutCleanupProtocol,
    ILayoutWorkspaceProtocol,
    ILayoutViewportProtocol,
):
    """Aggregate facade combining all 7 layout capability protocols."""

    @abstractmethod
    async def execute(self, request: LayoutOperationRequest) -> LayoutOperationResult:
        """Dispatch one layout operation by request VO type."""
        ...
