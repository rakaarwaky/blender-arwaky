"""Stateless result parsers for Geometry Nodes gateway responses.

Required gateway payload keys are validated up front and raise ``RuntimeError`` when
missing or wrong-typed, so truncated or malformed gateway faults are not masked by
silent defaults. Genuinely optional keys degrade to empty tuples or defaults.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .taxonomy_geometry_nodes_vo import (
    GeometryNodeGroupVO,
    GeometryNodeLinkVO,
    GeometryNodeMutationVO,
    GeometryNodeSocketVO,
)


def _required_key(raw: Mapping[str, Any], key: str) -> Any:
    if key not in raw:
        raise RuntimeError(f"Gateway result is missing required key: {key!r}")
    return raw[key]


def parse_group_result(raw: Mapping[str, Any]) -> GeometryNodeGroupVO:
    """Parse a raw gateway mapping into a typed GeometryNodeGroupVO.

    ``name``, ``node_count``, ``links``, and ``sockets`` are required keys; a missing or
    wrong-typed value raises ``RuntimeError``. ``attribute_names`` and non-Mapping
    link/socket entries are optional and degrade to empty tuples.
    """
    name = _required_key(raw, "name")
    if not isinstance(name, str):
        raise RuntimeError(f"Gateway result key 'name' must be a string, got {type(name).__name__}")
    node_count_raw = _required_key(raw, "node_count")
    if isinstance(node_count_raw, bool) or not isinstance(node_count_raw, (int, float)):
        raise RuntimeError(f"Gateway result key 'node_count' must be an integer, got {type(node_count_raw).__name__}")
    node_count = int(node_count_raw)
    raw_links = _required_key(raw, "links")
    if not isinstance(raw_links, list):
        raise RuntimeError(f"Gateway result key 'links' must be a list, got {type(raw_links).__name__}")
    links = tuple(
        GeometryNodeLinkVO(
            from_node=str(link["from_node"]),
            from_socket=str(link["from_socket"]),
            to_node=str(link["to_node"]),
            to_socket=str(link["to_socket"]),
        )
        for link in raw_links
        if isinstance(link, Mapping)
    )
    raw_sockets = _required_key(raw, "sockets")
    if not isinstance(raw_sockets, list):
        raise RuntimeError(f"Gateway result key 'sockets' must be a list, got {type(raw_sockets).__name__}")
    sockets = tuple(
        GeometryNodeSocketVO(
            name=str(socket["name"]),
            socket_type=str(socket["socket_type"]),
            is_output=bool(socket["is_output"]),
        )
        for socket in raw_sockets
        if isinstance(socket, Mapping)
    )
    raw_attrs = raw.get("attribute_names", [])
    attr_names = tuple(str(name) for name in (raw_attrs if isinstance(raw_attrs, list) else []))
    return GeometryNodeGroupVO(
        name=name,
        node_count=node_count,
        links=links,
        sockets=sockets,
        attribute_names=attr_names,
    )


def parse_mutation_result(raw: Mapping[str, Any], default_group_name: str = "") -> GeometryNodeMutationVO:
    """Parse a raw gateway mapping into a typed GeometryNodeMutationVO.

    ``changed`` is required and must be a boolean; ``group_name`` falls back to
    ``default_group_name`` when a legitimate gateway payload omits it, but a
    wrong-typed ``group_name`` or missing ``changed`` raises ``RuntimeError``.
    """
    group_name = raw.get("group_name", default_group_name)
    if not isinstance(group_name, str):
        raise RuntimeError(f"Gateway result key 'group_name' must be a string, got {type(group_name).__name__}")
    changed = _required_key(raw, "changed")
    if not isinstance(changed, bool):
        raise RuntimeError(f"Gateway result key 'changed' must be a boolean, got {type(changed).__name__}")
    obj_name = raw.get("object_name")
    mod_name = raw.get("modifier_name")
    raw_warnings = raw.get("warnings", [])
    warnings = tuple(str(w) for w in (raw_warnings if isinstance(raw_warnings, list) else []))
    return GeometryNodeMutationVO(
        group_name=group_name,
        changed=changed,
        object_name=str(obj_name) if obj_name is not None else None,
        modifier_name=str(mod_name) if mod_name is not None else None,
        message=str(raw.get("message", "")),
        warnings=warnings,
    )
