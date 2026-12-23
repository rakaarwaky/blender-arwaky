"""Layout owner schemas for the dispatcher action catalog."""

from __future__ import annotations

LAYOUT_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "get_scene_info": {
        "description": "Full scene metadata — object count, frame range, resolution, render engine",
        "parameters": {},
    },
    "get_object_info": {
        "description": "Get details of a specific object — location, rotation, scale, modifiers, materials",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the target object",
            },
        },
    },
    "cleanup_scene": {
        "description": "Remove objects from scene by mode",
        "parameters": {
            "mode": {
                "type": "string",
                "required": True,
                "description": "Cleanup scope",
                "enum": ["all", "objects", "meshes"],
            },
        },
    },
    "delete_object": {
        "description": "Remove an object from the scene",
        "parameters": {
            "object_name": {
                "type": "string",
                "required": True,
                "description": "Name of the object to delete",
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
