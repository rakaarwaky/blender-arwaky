"""Stateless result parsers for Geometry Nodes gateway responses."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .taxonomy_geometry_nodes_vo import (
    GeometryNodeGroupVO,
    GeometryNodeLinkVO,
    GeometryNodeMutationVO,
    GeometryNodeSocketVO,
)


def parse_group_result(raw: Mapping[str, Any]) -> GeometryNodeGroupVO:
    """Parse a raw gateway mapping into a typed GeometryNodeGroupVO."""
    raw_links = raw.get("links", [])
    links = tuple(
        GeometryNodeLinkVO(
            from_node=str(link["from_node"]),
            from_socket=str(link["from_socket"]),
            to_node=str(link["to_node"]),
            to_socket=str(link["to_socket"]),
        )
        for link in (raw_links if isinstance(raw_links, list) else [])
        if isinstance(link, Mapping)
    )
    raw_sockets = raw.get("sockets", [])
    sockets = tuple(
        GeometryNodeSocketVO(
            name=str(socket["name"]),
            socket_type=str(socket["socket_type"]),
            is_output=bool(socket["is_output"]),
        )
        for socket in (raw_sockets if isinstance(raw_sockets, list) else [])
        if isinstance(socket, Mapping)
    )
    raw_attrs = raw.get("attribute_names", [])
    attr_names = tuple(str(name) for name in (raw_attrs if isinstance(raw_attrs, list) else []))
    node_count_raw = raw.get("node_count", 0)
    node_count = int(node_count_raw) if isinstance(node_count_raw, (int, float, str)) else 0
    return GeometryNodeGroupVO(
        name=str(raw.get("name", "")),
        node_count=node_count,
        links=links,
        sockets=sockets,
        attribute_names=attr_names,
    )


def parse_mutation_result(raw: Mapping[str, Any], default_group_name: str = "") -> GeometryNodeMutationVO:
    """Parse a raw gateway mapping into a typed GeometryNodeMutationVO."""
    raw_warnings = raw.get("warnings", [])
    warnings = tuple(str(w) for w in (raw_warnings if isinstance(raw_warnings, list) else []))
    obj_name = raw.get("object_name")
    mod_name = raw.get("modifier_name")
    return GeometryNodeMutationVO(
        group_name=str(raw.get("group_name", default_group_name)),
        changed=bool(raw.get("changed", False)),
        object_name=str(obj_name) if obj_name is not None else None,
        modifier_name=str(mod_name) if mod_name is not None else None,
        message=str(raw.get("message", "")),
        warnings=warnings,
    )
