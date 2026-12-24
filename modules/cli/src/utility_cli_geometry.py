"""Geometry CLI action names and parameter schemas (AES406).

AES406: CLI action routing must declare all supported action names and their
expected parameter shapes as pure constants.  The CliActionRouter imports
this module and merges the action names into its local action sets.
"""

from __future__ import annotations

from typing import Any

# Action names that the CLI router will recognise as local geometry actions.
# These mirror the dispatcher action names under the "geometry_nodes" namespace.
GEOMETRY_ACTION_NAMES = {
    "inspect_geometry_node_group",
    "create_geometry_node_group",
    "set_geometry_node_link",
    "set_geometry_node_modifier",
}

# Human-readable descriptions for help / introspection.
GEOMETRY_ACTION_DESCRIPTIONS: dict[str, str] = {
    "inspect_geometry_node_group": "Inspect a Geometry Nodes group (nodes, sockets, links)",
    "create_geometry_node_group": "Create or reuse a Geometry Nodes group and optionally bind to modifier",
    "set_geometry_node_link": "Create a validated link between two node sockets in a Geometry Nodes group",
    "set_geometry_node_modifier": "Bind an existing Geometry Nodes group to an object modifier",
}

# Parameter schemas for validation / documentation.
GEOMETRY_ACTION_PARAMS: dict[str, dict[str, Any]] = {
    "inspect_geometry_node_group": {
        "node_group_name": {"type": "string", "required": True, "description": "Name of the Geometry Nodes group"},
    },
    "create_geometry_node_group": {
        "node_group_name": {
            "type": "string",
            "required": True,
            "description": "Name of the Geometry Nodes group to create/reuse",
        },
        "object_name": {
            "type": "string",
            "required": False,
            "description": "Optional object to bind the group to as a modifier",
        },
    },
    "set_geometry_node_link": {
        "node_group_name": {"type": "string", "required": True, "description": "Name of the Geometry Nodes group"},
        "from_node": {"type": "string", "required": True, "description": "Source node name"},
        "from_socket": {"type": "string", "required": True, "description": "Source socket name"},
        "to_node": {"type": "string", "required": True, "description": "Target node name"},
        "to_socket": {"type": "string", "required": True, "description": "Target socket name"},
    },
    "set_geometry_node_modifier": {
        "object_name": {
            "type": "string",
            "required": True,
            "description": "Name of the object to receive the modifier",
        },
        "node_group_name": {
            "type": "string",
            "required": True,
            "description": "Name of the Geometry Nodes group to bind",
        },
    },
}
