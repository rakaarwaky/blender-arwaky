"""Compositor taxonomy — domain events for the 8 compositor subsystems."""

from __future__ import annotations

from dataclasses import dataclass, field

COMPOSITOR_INPUT_CONFIGURED: str = "compositor.input.configured"
COMPOSITOR_OUTPUT_CONFIGURED: str = "compositor.output.configured"
COMPOSITOR_COLOR_CONFIGURED: str = "compositor.color.configured"
COMPOSITOR_FX_CONFIGURED: str = "compositor.fx.configured"
COMPOSITOR_MASK_CONFIGURED: str = "compositor.mask.configured"
COMPOSITOR_TRANSFORM_CONFIGURED: str = "compositor.transform.configured"
COMPOSITOR_GRAPH_MUTATED: str = "compositor.graph.mutated"
COMPOSITOR_ROUTING_CONFIGURED: str = "compositor.routing.configured"


@dataclass(frozen=True)
class CompositorDomainEvent:
    """Immutable compositor domain event emitted by subsystem executors."""

    event_name: str
    subsystem: str
    changed: bool
    node_name: str | None = None
    message: str = ""
    details: tuple[tuple[str, str], ...] = field(default_factory=tuple)
