"""Compositor taxonomy — domain events for the 8 compositor subsystems."""

from __future__ import annotations

from dataclasses import dataclass

from .taxonomy_compositor_constant import COMPOSITOR_EVENT_PREFIX

COMPOSITOR_INPUT_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.input.configured"
COMPOSITOR_OUTPUT_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.output.configured"
COMPOSITOR_COLOR_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.color.configured"
COMPOSITOR_FX_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.fx.configured"
COMPOSITOR_MASK_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.mask.configured"
COMPOSITOR_TRANSFORM_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.transform.configured"
COMPOSITOR_GRAPH_MUTATED: str = f"{COMPOSITOR_EVENT_PREFIX}.graph.mutated"
COMPOSITOR_ROUTING_CONFIGURED: str = f"{COMPOSITOR_EVENT_PREFIX}.routing.configured"


@dataclass(frozen=True)
class CompositorDomainEvent:
    """Immutable compositor domain event emitted by subsystem executors."""

    event_name: str
    subsystem: str
    changed: bool
    node_name: str | None = None
    message: str = ""
