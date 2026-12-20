"""Dispatcher taxonomy — Sculpting action schema constants (FR-Sculpting-001..006)."""

from __future__ import annotations

SCULPTING_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "set_sculpt_mode": {
        "description": "Toggle sculpt mode and symmetry axes on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "enabled": {"type": "boolean", "required": False, "default": True},
            "symmetry_x": {"type": "boolean", "required": False, "default": True},
            "symmetry_y": {"type": "boolean", "required": False, "default": False},
            "symmetry_z": {"type": "boolean", "required": False, "default": False},
        },
    },
    "symmetrize_sculpt": {
        "description": "Symmetrize sculpt mesh geometry along a direction",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "direction": {
                "type": "string",
                "required": False,
                "default": "NEGATIVE_X_TO_POSITIVE_X",
                "enum": [
                    "NEGATIVE_X_TO_POSITIVE_X",
                    "POSITIVE_X_TO_NEGATIVE_X",
                    "NEGATIVE_Y_TO_POSITIVE_Y",
                    "POSITIVE_Y_TO_NEGATIVE_Y",
                    "NEGATIVE_Z_TO_POSITIVE_Z",
                    "POSITIVE_Z_TO_NEGATIVE_Z",
                ],
            },
        },
    },
    "set_pivot_position": {
        "description": "Set sculpt pivot position mode on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "pivot_mode": {
                "type": "string",
                "required": False,
                "default": "ORIGIN",
                "enum": ["ORIGIN", "UNMASKED", "BORDER", "ACTIVE", "SURFACE"],
            },
        },
    },
    "apply_brush_stroke": {
        "description": "Apply a bounded sculpt brush stroke on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "brush_type": {
                "type": "string",
                "required": False,
                "default": "DRAW",
                "enum": [
                    "DRAW",
                    "CLAY",
                    "CLAY_STRIPS",
                    "CREASE",
                    "GRAB",
                    "INFLATE",
                    "SMOOTH",
                    "FLATTEN",
                    "PINCH",
                    "SNAKE_HOOK",
                    "MASK",
                ],
            },
            "radius": {"type": "number", "required": False, "default": 0.25},
            "strength": {"type": "number", "required": False, "default": 0.5},
            "stroke_points": {"type": "any", "required": True, "description": "List of stroke points"},
        },
    },
    "apply_mesh_filter": {
        "description": "Apply a bounded global sculpt mesh filter",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "filter_type": {
                "type": "string",
                "required": False,
                "default": "SMOOTH",
                "enum": ["SMOOTH", "SCALE", "INFLATE", "SPHERE", "RANDOM", "RELAX"],
            },
            "strength": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "apply_cloth_filter": {
        "description": "Apply a bounded sculpt cloth filter",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "filter_type": {
                "type": "string",
                "required": False,
                "default": "GRAVITY",
                "enum": ["GRAVITY", "INFLATE", "EXPAND", "PINCH", "SCALE"],
            },
            "strength": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "configure_dyntopo": {
        "description": "Configure Dynamic Topology (Dyntopo) state and detail parameters",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "enabled": {"type": "boolean", "required": False, "default": True},
            "detail_size": {"type": "number", "required": False, "default": 12.0},
            "refine_method": {
                "type": "string",
                "required": False,
                "default": "SUBDIVIDE_COLLAPSE",
                "enum": ["SUBDIVIDE", "COLLAPSE", "SUBDIVIDE_COLLAPSE"],
            },
            "type_method": {
                "type": "string",
                "required": False,
                "default": "RELATIVE",
                "enum": ["RELATIVE", "CONSTANT", "BRUSH", "MANUAL"],
            },
        },
    },
    "flood_fill_dyntopo": {
        "description": "Execute Dyntopo detail flood fill on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "detail_size": {"type": "number", "required": False, "default": 12.0},
        },
    },
    "configure_multires": {
        "description": "Configure Multiresolution modifier levels on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "levels": {"type": "integer", "required": False, "default": 1},
            "sculpt_levels": {"type": "integer", "required": False, "default": 1},
            "render_levels": {"type": "integer", "required": False, "default": 2},
        },
    },
    "subdivide_multires": {
        "description": "Subdivide Multiresolution modifier by bounded levels",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "levels": {"type": "integer", "required": False, "default": 1},
        },
    },
    "voxel_remesh": {
        "description": "Execute bounded voxel remesh on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "voxel_size": {"type": "number", "required": False, "default": 0.1},
        },
    },
    "quad_remesh": {
        "description": "Execute bounded QuadriFlow remesh on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "target_faces": {"type": "integer", "required": False, "default": 4000},
        },
    },
    "init_mask": {
        "description": "Initialize sculpt mask on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "init_mode": {
                "type": "string",
                "required": False,
                "default": "CLEAR",
                "enum": ["CLEAR", "FILL", "INVERT", "RANDOM", "LOOSE_PARTS", "BOUNDARY"],
            },
        },
    },
    "filter_mask": {
        "description": "Apply a bounded sculpt mask filter",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "filter_type": {
                "type": "string",
                "required": False,
                "default": "SMOOTH",
                "enum": ["SMOOTH", "SHARPEN", "GROW", "SHRINK", "CONTRAST_INCREASE", "CONTRAST_DECREASE"],
            },
            "iterations": {"type": "integer", "required": False, "default": 1},
        },
    },
    "mask_from_cavity": {
        "description": "Generate sculpt mask from mesh cavity",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "threshold": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "extract_masked_mesh": {
        "description": "Extract masked geometry into a new mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "extracted_name": {"type": "string", "required": False, "default": ""},
        },
    },
    "init_face_sets": {
        "description": "Initialize sculpt face sets from mesh attributes",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "init_mode": {
                "type": "string",
                "required": False,
                "default": "LOOSE_PARTS",
                "enum": ["LOOSE_PARTS", "MATERIALS", "NORMALS", "UV_SEAMS", "CREASE", "SHARP_EDGES", "BEVEL_WEIGHT"],
            },
        },
    },
    "create_face_set": {
        "description": "Create a sculpt face set from active mask",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
        },
    },
    "edit_face_set": {
        "description": "Edit sculpt face sets (grow, shrink, delete)",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "edit_mode": {
                "type": "string",
                "required": False,
                "default": "GROW",
                "enum": ["GROW", "SHRINK", "DELETE_GEOMETRY", "MODIFY_ACTIVE"],
            },
            "strength": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "extract_face_set": {
        "description": "Extract active face set into a new mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "extracted_name": {"type": "string", "required": False, "default": ""},
        },
    },
}
