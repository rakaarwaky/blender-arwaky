"""Dispatcher taxonomy — Sculpting action schema constants (FR-Sculpting-001..006)."""

from __future__ import annotations

from modules.sculpting.src.taxonomy_sculpting_constant import (
    VALID_BRUSH_TYPES,
    VALID_CLOTH_FILTER_TYPES,
    VALID_DYNTOPO_REFINE_METHODS,
    VALID_DYNTOPO_TYPE_METHODS,
    VALID_FACE_SET_EDIT_MODES,
    VALID_FACE_SET_INIT_MODES,
    VALID_MASK_FILTER_TYPES,
    VALID_MASK_INIT_MODES,
    VALID_MESH_FILTER_TYPES,
    VALID_PIVOT_MODES,
    VALID_SYMMETRY_DIRECTIONS,
)

SCULPTING_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "set_sculpt_mode": {
        "description": "Toggle sculpt mode and symmetry axes on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "enabled": {"type": "boolean", "required": False, "default": True},
            "symmetry_x": {"type": "boolean", "required": False, "default": False},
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
                "default": "POSITIVE_X",
                "enum": sorted(VALID_SYMMETRY_DIRECTIONS),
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
                "enum": sorted(VALID_PIVOT_MODES),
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
                "enum": sorted(VALID_BRUSH_TYPES),
            },
            "radius": {"type": "number", "required": False, "default": 50.0},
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
                "enum": sorted(VALID_MESH_FILTER_TYPES),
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
                "enum": sorted(VALID_CLOTH_FILTER_TYPES),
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
                "enum": sorted(VALID_DYNTOPO_REFINE_METHODS),
            },
            "type_method": {
                "type": "string",
                "required": False,
                "default": "RELATIVE",
                "enum": sorted(VALID_DYNTOPO_TYPE_METHODS),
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
            "render_levels": {"type": "integer", "required": False, "default": 1},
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
            "voxel_size": {"type": "number", "required": False, "default": 0.05},
        },
    },
    "quad_remesh": {
        "description": "Execute bounded QuadriFlow remesh on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "target_faces": {"type": "integer", "required": False, "default": 5000},
        },
    },
    "init_mask": {
        "description": "Initialize sculpt mask on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "init_mode": {
                "type": "string",
                "required": False,
                "default": "RANDOM_PER_VERTEX",
                "enum": sorted(VALID_MASK_INIT_MODES),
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
                "enum": sorted(VALID_MASK_FILTER_TYPES),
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
                "enum": sorted(VALID_FACE_SET_INIT_MODES),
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
                "enum": sorted(VALID_FACE_SET_EDIT_MODES),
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
