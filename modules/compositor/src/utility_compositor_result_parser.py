"""Compositor utility: pure gateway result parsers."""

from __future__ import annotations

import json
import logging
import math
from collections.abc import Awaitable, Callable, Mapping

from .taxonomy_compositor_event import CompositorDomainEvent
from .taxonomy_compositor_vo import (
    CompositorGraphVO,
    CompositorLinkVO,
    CompositorMutationVO,
    CompositorNodeVO,
)

logger = logging.getLogger("BlenderMCPServer")


async def execute_compositor_code(
    execute_fn: Callable[[str], Awaitable[object]],
    code: str,
) -> Mapping[str, object]:
    """Execute Blender code via the injected gateway callable and parse the result mapping."""
    raw = await execute_fn(code)
    return parse_compositor_gateway_result(raw)


async def emit_compositor_event(
    emit_fn: Callable[[CompositorDomainEvent], Awaitable[None]] | None,
    event_name: str,
    subsystem: str,
    mutation: CompositorMutationVO,
) -> None:
    """Emit a compositor domain event, logging and swallowing emitter failures."""
    if emit_fn is None:
        return
    event = CompositorDomainEvent(
        event_name=event_name,
        subsystem=subsystem,
        changed=mutation.changed,
        node_name=mutation.node_name,
        message=mutation.message,
    )
    try:
        await emit_fn(event)
    except Exception:
        logger.warning("Failed to emit %s", event_name)


def parse_compositor_gateway_result(raw: object) -> Mapping[str, object]:
    """Normalize gateway execution outputs into a mapping."""
    if isinstance(raw, Mapping):
        if "result" in raw and isinstance(raw["result"], str):
            try:
                parsed = json.loads(raw["result"])
                if isinstance(parsed, Mapping):
                    return parsed
            except json.JSONDecodeError:
                pass
        return raw

    data = getattr(raw, "data", None)
    if isinstance(data, Mapping):
        return data
    if isinstance(data, str):
        try:
            parsed = json.loads(data)
            if isinstance(parsed, Mapping):
                return parsed
        except json.JSONDecodeError:
            pass

    raise RuntimeError("Gateway returned a non-object compositor result")


def parse_compositor_graph_vo(result: Mapping[str, object]) -> CompositorGraphVO:
    """Convert raw gateway dictionary into CompositorGraphVO."""
    raw_nodes = result.get("nodes")
    node_list = raw_nodes if isinstance(raw_nodes, (list, tuple)) else ()
    nodes = tuple(
        CompositorNodeVO(
            name=str(node.get("name", "")),
            node_type=str(node.get("node_type", "")),
            inputs=tuple(str(v) for v in node.get("inputs", []))
            if isinstance(node.get("inputs"), (list, tuple))
            else (),
            outputs=tuple(str(v) for v in node.get("outputs", []))
            if isinstance(node.get("outputs"), (list, tuple))
            else (),
            metadata=dict(node["metadata"]) if isinstance(node.get("metadata"), Mapping) else {},
        )
        for node in node_list
        if isinstance(node, Mapping)
    )
    raw_links = result.get("links")
    link_list = raw_links if isinstance(raw_links, (list, tuple)) else ()
    links = tuple(
        CompositorLinkVO(
            from_node=str(link.get("from_node", "")),
            from_socket=str(link.get("from_socket", "")),
            to_node=str(link.get("to_node", "")),
            to_socket=str(link.get("to_socket", "")),
        )
        for link in link_list
        if isinstance(link, Mapping)
    )
    raw_effects = result.get("effects")
    effects = tuple(str(e) for e in raw_effects) if isinstance(raw_effects, (list, tuple)) else ()
    return CompositorGraphVO(
        use_nodes=bool(result.get("use_nodes", False)),
        nodes=nodes,
        links=links,
        effects=effects,
    )


def parse_compositor_mutation_vo(
    result: Mapping[str, object],
    *,
    default_changed: bool = True,
) -> CompositorMutationVO:
    """Convert raw gateway dictionary into CompositorMutationVO."""
    raw_warnings = result.get("warnings")
    warnings = tuple(str(w) for w in raw_warnings) if isinstance(raw_warnings, (list, tuple)) else ()
    raw_meta = result.get("metadata")
    metadata = dict(raw_meta) if isinstance(raw_meta, Mapping) else {}
    raw_item_count = result.get("item_count")
    item_count = (
        int(raw_item_count)
        if isinstance(raw_item_count, (int, float))
        and not isinstance(raw_item_count, bool)
        and math.isfinite(raw_item_count)
        else 0
    )
    return CompositorMutationVO(
        changed=bool(result.get("changed", default_changed)),
        node_name=str(result["node_name"]) if result.get("node_name") else None,
        use_nodes=bool(result["use_nodes"]) if result.get("use_nodes") is not None else None,
        message=str(result.get("message", "")),
        warnings=warnings,
        output_path=str(result["output_path"]) if result.get("output_path") else None,
        active_format=str(result["active_format"]) if result.get("active_format") else None,
        item_count=item_count,
        metadata=metadata,
    )
