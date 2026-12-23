"""Layout owner schemas for the dispatcher action catalog.

Moved from the removed ``scene``/``object`` domains in PR 17; keep this file
in sync with ``modules/shared/src/taxonomy_command_catalog_constant.py`` and
``LAYOUT_METHOD_NAMES`` in ``modules/layout/src/utility_layout_param_builder.py``.
"""

from __future__ import annotations

LAYOUT_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "get_scene_info": {
        "description": "Full scene metadata — object count, frame range, resolution, render engine",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": False,
                "description": "Optional object name to inspect; scene-wide when omitted",
            },
            "filter_type": {
                "type": "string",
                "required": False,
                "description": "Filter returned objects by type (e.g. MESH, EMPTY, LIGHT, CAMERA)",
            },
            "limit": {"type": "integer", "required": False, "default": 100},
            "include_hidden": {"type": "boolean", "required": False, "default": False},
            "detail_level": {"type": "string", "required": False, "default": "standard"},
        },
    },
    "get_object_info": {
        "description": "Get details of a specific object — location, rotation, scale, modifiers, materials",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the target object (legacy alias: name)",
            },
        },
    },
    "cleanup_scene": {
        "description": "Remove objects from scene by scope; defaults to a non-destructive dry run",
        "parameters": {
            "scope": {
                "type": "string",
                "required": False,
                "description": "Cleanup scope: ALL_UNPROTECTED, EMPTY_COLLECTIONS, or ORPHANS",
                "enum": ["ALL_UNPROTECTED", "EMPTY_COLLECTIONS", "ORPHANS"],
                "default": "ORPHANS",
            },
            "mode": {
                "type": "string",
                "required": False,
                "description": "Legacy cleanup scope alias: maps to scope ALL_UNPROTECTED, EMPTY_COLLECTIONS, or ORPHANS",
                "enum": ["all", "objects", "meshes"],
            },
            "dry_run": {
                "type": "boolean",
                "required": False,
                "description": "Preview candidates without removing anything",
                "default": True,
            },
            "protected_names": {
                "type": "array[string]",
                "required": False,
                "description": "Object names that must never be removed",
            },
            "force": {
                "type": "boolean",
                "required": False,
                "description": "Skip destructive-confirmation guard",
                "default": False,
            },
        },
    },
    "delete_object": {
        "description": "Remove an object from the scene",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the object to delete (legacy alias: name)",
            },
            "purge_data": {
                "type": "boolean",
                "required": False,
                "description": "Also remove orphan data blocks",
                "default": False,
            },
            "force": {
                "type": "boolean",
                "required": False,
                "description": "Skip destructive-confirmation guard",
                "default": False,
            },
        },
    },
    "place_asset": {
        "description": "Place an imported asset into the scene at a specific position",
        "parameters": {
            "asset_ref": {
                "type": "string",
                "required": True,
                "description": "Asset reference or name to place (legacy aliases: asset_id, name)",
            },
            "instance_name": {"type": "string", "required": False},
            "collection_name": {"type": "string", "required": False},
            "location": {
                "type": "array[number]",
                "required": False,
                "description": "Placement location [x, y, z]",
                "default": [0.0, 0.0, 0.0],
            },
            "rotation": {
                "type": "array[number]",
                "required": False,
                "description": "Rotation [x, y, z] in radians",
                "default": [0.0, 0.0, 0.0],
            },
            "scale": {
                "type": "array[number]",
                "required": False,
                "description": "Scale [x, y, z]",
                "default": [1.0, 1.0, 1.0],
            },
            "linked": {
                "type": "boolean",
                "required": False,
                "description": "Link rather than move the asset",
                "default": False,
            },
        },
    },
    "create_collection": {
        "description": "Create or reuse a Blender collection and link it under a parent or scene root",
        "parameters": {
            "collection_name": {"type": "string", "required": True, "description": "Collection name"},
            "parent_collection": {
                "type": "string",
                "required": False,
                "description": "Optional parent collection name",
            },
        },
    },
    "link_to_collection": {
        "description": "Link or unlink objects in a target collection",
        "parameters": {
            "collection_name": {"type": "string", "required": True, "description": "Target collection name"},
            "object_names": {
                "type": "array[string]",
                "required": False,
                "description": "Object names to link or unlink",
            },
            "object_name": {"type": "string", "required": False, "description": "Single object name"},
            "unlink": {"type": "boolean", "required": False, "default": False},
        },
    },
    "set_parent": {
        "description": "Set or clear an object's parent object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Child object name"},
            "parent_object_name": {
                "type": "string",
                "required": False,
                "description": "Parent object name (omit to clear parent)",
            },
        },
    },
    "set_collection_visibility": {
        "description": "Set viewport and/or render visibility for a collection",
        "parameters": {
            "collection_name": {"type": "string", "required": True, "description": "Collection name"},
            "hide_viewport": {"type": "boolean", "required": False},
            "hide_render": {"type": "boolean", "required": False},
        },
    },
    "set_workspace": {
        "description": "Switch the active Blender workspace",
        "parameters": {
            "workspace_name": {"type": "string", "required": True, "description": "Target workspace name"},
        },
    },
    "set_area_space": {
        "description": "Configure editor space type for a screen area",
        "parameters": {
            "area_index": {"type": "integer", "required": False, "default": 0},
            "space_type": {"type": "string", "required": True, "description": "Target editor space type"},
        },
    },
    "split_area": {
        "description": "Split a screen area along a direction and factor",
        "parameters": {
            "area_index": {"type": "integer", "required": False, "default": 0},
            "split_direction": {
                "type": "string",
                "required": False,
                "enum": ["VERTICAL", "HORIZONTAL"],
                "default": "VERTICAL",
            },
            "split_factor": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "set_viewport_shading": {
        "description": "Set 3D viewport shading mode",
        "parameters": {
            "shading_mode": {
                "type": "string",
                "required": True,
                "enum": ["WIREFRAME", "SOLID", "MATERIAL", "RENDERED"],
            },
        },
    },
    "frame_viewport": {
        "description": "Frame a named object or all objects in the 3D viewport",
        "parameters": {
            "frame_target": {"type": "string", "required": False, "description": "Object name to frame"},
            "view_all": {"type": "boolean", "required": False, "default": False},
        },
    },
    "set_viewport_view": {
        "description": "Set 3D viewport perspective, view location, and view distance",
        "parameters": {
            "view_perspective": {
                "type": "string",
                "required": False,
                "enum": ["PERSP", "ORTHO", "CAMERA"],
            },
            "view_location": {"type": "array[number]", "required": False, "description": "Target [x, y, z]"},
            "view_distance": {"type": "number", "required": False, "description": "Camera-to-target distance"},
        },
    },
}
