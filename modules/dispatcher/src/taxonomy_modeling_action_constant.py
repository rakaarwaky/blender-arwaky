"""Modeling domain action schemas (FR-Modeling-006..010).

Canonical action definitions for the modeling feature, consumed by the
dispatcher catalog and MCP/CLI surfaces.
"""

from __future__ import annotations

MODELING_ACTION_SCHEMAS: dict[str, dict[str, dict[str, object]]] = {
    "transform_mesh_geometry": {
        "description": "Translate or scale mesh geometry in edit mode with a bounded 3D vector",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "vector": {
                "type": "array[number]",
                "required": True,
                "description": "Translation [x, y, z] in Blender units",
                "default": [0, 0, 0],
            },
        },
    },
    "set_mesh_origin": {
        "description": "Align an object's origin to a bounded geometry reference",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "origin_type": {
                "type": "string",
                "required": False,
                "enum": ["ORIGIN_GEOMETRY", "ORIGIN_CURSOR", "ORIGIN_CURSOR_CENTER", "ORIGIN_CENTER_OF_MASS"],
                "default": "ORIGIN_GEOMETRY",
            },
        },
    },
    "symmetrize_mesh": {
        "description": "Symmetrize mesh geometry along a validated global axis",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "axis": {
                "type": "string",
                "required": False,
                "enum": ["POSITIVE_X", "NEGATIVE_X", "POSITIVE_Y", "NEGATIVE_Y", "POSITIVE_Z", "NEGATIVE_Z"],
                "default": "NEGATIVE_X",
            },
        },
    },
    "apply_object_transform": {
        "description": "Apply object-level transforms into mesh data with bounded flags",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "location": {"type": "boolean", "required": False, "default": True},
            "rotation": {"type": "boolean", "required": False, "default": True},
            "scale": {"type": "boolean", "required": False, "default": True},
        },
    },
    "unwrap_uv": {
        "description": "Unwrap or project UV coordinates using a bounded method set",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "method": {
                "type": "string",
                "required": False,
                "enum": ["UNWRAP", "SMART_PROJECT", "CUBE_PROJECT"],
                "default": "UNWRAP",
            },
            "uv_layer_name": {"type": "string", "required": False, "default": "UVMap"},
            "angle_limit": {"type": "number", "required": False, "default": 66.0},
        },
    },
    "pack_uv_islands": {
        "description": "Pack UV islands into the active UV layer with a bounded margin",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "uv_layer_name": {"type": "string", "required": False, "default": "UVMap"},
            "island_margin": {"type": "number", "required": False, "default": 0.02},
        },
    },
    "create_uv_layer": {
        "description": "Create or ensure a named UV map layer on a mesh",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "uv_layer_name": {"type": "string", "required": False, "default": "UVMap"},
        },
    },
    "create_vertex_group": {
        "description": "Create a vertex group and assign bounded weights to vertex indices",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "name": {"type": "string", "required": True},
            "indices": {"type": "array[integer]", "required": False, "default": []},
            "weight": {"type": "number", "required": False, "default": 1.0},
        },
    },
    "assign_vertex_weights": {
        "description": "Assign bounded weights to vertex indices in an existing vertex group",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "name": {"type": "string", "required": True},
            "indices": {"type": "array[integer]", "required": True},
            "weight": {"type": "number", "required": False, "default": 1.0},
        },
    },
    "create_mesh_attribute": {
        "description": "Create a generic mesh attribute with a validated domain and data type",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "name": {"type": "string", "required": True},
            "domain": {
                "type": "string",
                "required": False,
                "enum": ["POINT", "EDGE", "FACE"],
                "default": "POINT",
            },
            "data_type": {
                "type": "string",
                "required": False,
                "enum": ["FLOAT", "INT", "FLOAT_VECTOR", "INT_VECTOR", "COLOR", "BYTE_COLOR", "BOOLEAN", "FLOAT_COLOR"],
                "default": "FLOAT",
            },
        },
    },
}
