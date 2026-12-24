"""Geometry Nodes action schemas — extracted for AES301 compliance.

AES301: Action schemas are pure constants with no I/O, imports, or runtime
computation.  The dispatcher composition root imports this module and merges
it into the global action schema catalog, mirroring the ANIMATION_ACTION_SCHEMAS
and PLUGIN_ACTION_SCHEMAS extraction pattern.
"""

from __future__ import annotations

# Each entry mirrors the geometry_nodes section that was previously inline in
# taxonomy_dispatcher_constant.py.  The dispatcher root now imports this
# dictionary instead of carrying the geometry schemas inline.
#
# Matches the ANIMATION_ACTION_SCHEMAS / PLUGIN_ACTION_SCHEMAS pattern.
GEOMETRY_NODES_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "inspect_geometry_node_group": {
        "description": "Inspect a Geometry Nodes group with bounded node, socket, and link metadata",
        "parameters": {
            "node_group_name": {"type": "string", "required": True},
        },
    },
    "create_geometry_node_group": {
        "description": "Create or reuse a Geometry Nodes group and optionally bind it to an object modifier",
        "parameters": {
            "node_group_name": {"type": "string", "required": True},
            "object_name": {"type": "string", "required": False},
        },
    },
    "set_geometry_node_link": {
        "description": "Create a validated link between sockets in a Geometry Nodes group",
        "parameters": {
            "node_group_name": {"type": "string", "required": True},
            "from_node": {"type": "string", "required": True},
            "from_socket": {"type": "string", "required": True},
            "to_node": {"type": "string", "required": True},
            "to_socket": {"type": "string", "required": True},
        },
    },
    "set_geometry_node_modifier": {
        "description": "Bind an existing Geometry Nodes group to an object modifier",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "node_group_name": {"type": "string", "required": True},
        },
    },
}
