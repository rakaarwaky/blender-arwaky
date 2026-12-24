"""Modeling domain action schemas.

Canonical action definitions for the modeling feature, consumed by the
dispatcher catalog and MCP/CLI surfaces.  The modeling domain is a flat
action map (action name -> schema) — one constant, one domain, one file.
"""

from __future__ import annotations

# Intentional cross-module import: the dispatcher catalog reuses the modeling
# domain's own enum constants (ALLOWED_MODIFIER_ACTIONS, ALLOWED_MODIFIER_TYPES,
# ALLOWED_PRIMITIVE_TYPES) so schema enums stay in sync with the feature that
# owns them — modeling is the source of truth for these values.  The
# dispatcher→modeling direction is deliberate and scoped to this one import;
# no other dispatcher module imports from modeling.
from modules.modeling.src.taxonomy_modeling_constant import (
    ALLOWED_MODIFIER_ACTIONS,
    ALLOWED_MODIFIER_TYPES,
    ALLOWED_PRIMITIVE_TYPES,
)

MODELING_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "transform_mesh_geometry": {
        "description": "Translate or scale mesh geometry in edit mode with a bounded 3D vector",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "vector": {
                "type": "array[number]",
                "required": True,
                "description": "Translation [x, y, z] in Blender units",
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
    "create_primitive": {
        "description": "Create a Blender primitive object in the scene",
        "parameters": {
            "primitive_type": {
                "type": "string",
                "required": True,
                "description": "Primitive type",
                "enum": sorted(ALLOWED_PRIMITIVE_TYPES),
            },
            "name": {
                "type": "string",
                "required": False,
                "description": "Object name (Blender assigns default if empty)",
            },
            "location": {
                "type": "array[number]",
                "required": False,
                "description": "Placement location [x, y, z]",
                "default": [0.0, 0.0, 0.0],
            },
            "size": {
                "type": "number",
                "required": False,
                "description": "Primitive size",
                "default": 2.0,
            },
            "segments": {
                "type": "integer",
                "required": False,
                "description": "Segments for curved primitives",
                "default": 32,
            },
        },
    },
    "set_object_transform": {
        "description": "Set location, rotation, or scale on an object",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the target object",
            },
            "location": {
                "type": "array[number]",
                "required": False,
                "description": "Location [x, y, z]",
            },
            "rotation": {
                "type": "array[number]",
                "required": False,
                "description": "Rotation [x, y, z] in radians",
            },
            "scale": {
                "type": "array[number]",
                "required": False,
                "description": "Scale [x, y, z]",
            },
        },
    },
    "apply_modifier": {
        "description": "Add, configure, apply, or remove a modifier on a mesh object",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the target object",
            },
            "modifier_name": {
                "type": "string",
                "required": False,
                "description": "Modifier name",
            },
            "modifier_type": {
                "type": "string",
                "required": False,
                "description": "Modifier type",
                "enum": sorted(ALLOWED_MODIFIER_TYPES),
                "default": "SUBSURF",
            },
            "parameters": {
                "type": "any",
                "required": False,
                "description": "Modifier parameters as an object",
            },
            "action": {
                "type": "string",
                "required": False,
                "description": "Modifier action",
                "enum": sorted(ALLOWED_MODIFIER_ACTIONS),
                "default": "add",
            },
        },
    },
}
