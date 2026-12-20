"""Compositor domain contract: compositor aggregate.

Combines the 8 subsystem protocols (FR-Compositor-001..008).
Agent implements this aggregate; surface layers depend on this facade.
"""

from __future__ import annotations

from abc import abstractmethod

from .contract_compositor_protocol import (
    ICompositorColorProtocol,
    ICompositorFxProtocol,
    ICompositorGraphProtocol,
    ICompositorInputProtocol,
    ICompositorMaskProtocol,
    ICompositorOutputProtocol,
    ICompositorRoutingProtocol,
    ICompositorTransformProtocol,
)
from .taxonomy_compositor_vo import (
    CompositorRequestVO,
    CompositorResponseVO,
)


class ICompositorAggregate(
    ICompositorInputProtocol,
    ICompositorOutputProtocol,
    ICompositorColorProtocol,
    ICompositorFxProtocol,
    ICompositorMaskProtocol,
    ICompositorTransformProtocol,
    ICompositorGraphProtocol,
    ICompositorRoutingProtocol,
):
    """Facade for compositor feature behavior across 8 subsystem protocols."""

    @abstractmethod
    async def execute(self, request: CompositorRequestVO) -> CompositorResponseVO:
        """Dispatch a compositor operation by request type."""
        ...


# Aggregate-level aliases: canonical request/response VOs exposed at the facade.
CompositorRequest = CompositorRequestVO
CompositorResponse = CompositorResponseVO
