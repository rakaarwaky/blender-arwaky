"""Compositor feature module — AES implementation across 8 subsystems."""

from .agent_compositor_orchestrator import CompositorOrchestrator
from .contract_compositor_aggregate import ICompositorAggregate
from .root_compositor_container import CompositorContainer, create_compositor_feature

__all__ = [
    "CompositorContainer",
    "CompositorOrchestrator",
    "ICompositorAggregate",
    "create_compositor_feature",
]
