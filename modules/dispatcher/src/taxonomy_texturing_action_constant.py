"""Dispatcher taxonomy — Texturing action schema constants."""

from __future__ import annotations

TEXTURING_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "create_image": {
        "description": "Create a new Blender image data-block",
        "parameters": {
            "name": {"type": "string", "required": True, "description": "Image name"},
            "width": {"type": "integer", "required": False, "description": "Image width (1..16384)"},
            "height": {"type": "integer", "required": False, "description": "Image height (1..16384)"},
            "color_space": {
                "type": "string",
                "required": False,
                "description": "Color space (sRGB, Non-Color, Linear, Raw)",
            },
        },
    },
    "open_image": {
        "description": "Open an external image file with security path validation",
        "parameters": {
            "name": {"type": "string", "required": True, "description": "Image name"},
            "filepath": {"type": "string", "required": True, "description": "External image file path"},
        },
    },
    "resize_image": {
        "description": "Resize an existing Blender image data-block",
        "parameters": {
            "name": {"type": "string", "required": True, "description": "Image name"},
            "width": {"type": "integer", "required": True, "description": "Target width"},
            "height": {"type": "integer", "required": True, "description": "Target height"},
        },
    },
    "reload_image": {
        "description": "Reload a file-backed Blender image data-block",
        "parameters": {
            "name": {"type": "string", "required": True, "description": "Image name"},
        },
    },
    "transform_image": {
        "description": "Transform an image (FLIP_HORIZONTAL, FLIP_VERTICAL, INVERT)",
        "parameters": {
            "name": {"type": "string", "required": True, "description": "Image name"},
            "operation": {"type": "string", "required": True, "description": "Transform operation"},
        },
    },
    "add_paint_slot": {
        "description": "Add a shader image paint slot to a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "slot_type": {"type": "string", "required": False, "description": "Paint slot type"},
            "width": {"type": "integer", "required": False, "description": "Slot image width"},
            "height": {"type": "integer", "required": False, "description": "Slot image height"},
        },
    },
    "apply_texture_paint": {
        "description": "Apply texture paint brush strokes to a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "color": {"type": "array", "required": False, "description": "RGBA color tuple"},
            "stroke_points": {"type": "array", "required": False, "description": "List of 3D stroke points"},
        },
    },
    "project_image_paint": {
        "description": "Project an image onto a mesh object in texture paint mode",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "slot_type": {"type": "string", "required": False, "description": "Target paint slot type"},
            "image_name": {"type": "string", "required": False, "description": "Source image name"},
        },
    },
    "set_vertex_color": {
        "description": "Set vertex color on a mesh color attribute layer",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "layer_name": {"type": "string", "required": False, "description": "Color attribute layer name"},
            "color": {"type": "array", "required": False, "description": "RGBA color tuple"},
        },
    },
    "smooth_vertex_color": {
        "description": "Smooth vertex colors on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "layer_name": {"type": "string", "required": False, "description": "Color attribute layer name"},
        },
    },
    "bake_vertex_dirt": {
        "description": "Bake ambient occlusion dirt into vertex colors",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "layer_name": {"type": "string", "required": False, "description": "Color attribute layer name"},
            "blur_strength": {"type": "number", "required": False, "description": "Blur strength (0.0..1.0)"},
            "dirt_angle": {"type": "number", "required": False, "description": "Dirt angle in degrees (0.0..180.0)"},
        },
    },
    "adjust_vertex_color": {
        "description": "Adjust vertex colors via HSV or LEVELS",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "layer_name": {"type": "string", "required": False, "description": "Color attribute layer name"},
            "operation": {"type": "string", "required": False, "description": "HSV or LEVELS"},
            "hue": {"type": "number", "required": False, "description": "Hue shift"},
            "saturation": {"type": "number", "required": False, "description": "Saturation factor"},
            "value": {"type": "number", "required": False, "description": "Value factor"},
        },
    },
    "set_weight": {
        "description": "Set vertex weight for a mesh vertex group",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "vertex_group": {"type": "string", "required": True, "description": "Vertex group name"},
            "weight": {"type": "number", "required": False, "description": "Weight value (0.0..1.0)"},
        },
    },
    "apply_weight_gradient": {
        "description": "Apply a linear weight gradient to a mesh vertex group",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "vertex_group": {"type": "string", "required": True, "description": "Vertex group name"},
            "weight": {"type": "number", "required": False, "description": "Weight value (0.0..1.0)"},
            "gradient_points": {"type": "array", "required": False, "description": "Start and end 2D screen points"},
        },
    },
    "assign_weights_from_bones": {
        "description": "Assign vertex weights from armature bones",
        "parameters": {
            "object_name": {"type": "string", "required": True, "description": "Target mesh object name"},
            "vertex_group": {"type": "string", "required": True, "description": "Vertex group name"},
            "mode": {"type": "string", "required": False, "description": "AUTOMATIC or ENVELOPES"},
        },
    },
    "create_texture": {
        "description": "Create or update a procedural Blender texture",
        "parameters": {
            "texture_name": {"type": "string", "required": True, "description": "Texture data-block name"},
            "texture_type": {"type": "string", "required": False, "description": "Procedural texture type"},
            "parameters": {"type": "object", "required": False, "description": "Texture properties"},
        },
    },
    "configure_texture_nodes": {
        "description": "Configure TextureNodeTree nodes for a procedural texture",
        "parameters": {
            "texture_name": {"type": "string", "required": True, "description": "Texture data-block name"},
            "node_specs": {"type": "array", "required": False, "description": "Node specifications (<= 256)"},
        },
    },
    "add_udim_tile": {
        "description": "Add a UDIM tile to a tiled image",
        "parameters": {
            "image_name": {"type": "string", "required": True, "description": "Target image name"},
            "tile_number": {"type": "integer", "required": False, "description": "UDIM tile index (1001..2000)"},
            "width": {"type": "integer", "required": False, "description": "Tile width"},
            "height": {"type": "integer", "required": False, "description": "Tile height"},
        },
    },
    "remove_udim_tile": {
        "description": "Remove a UDIM tile from a tiled image",
        "parameters": {
            "image_name": {"type": "string", "required": True, "description": "Target image name"},
            "tile_number": {"type": "integer", "required": True, "description": "UDIM tile index (1001..2000)"},
        },
    },
    "manage_render_slot": {
        "description": "Manage image editor render slots (ADD, CLEAR, CYCLE, SET)",
        "parameters": {
            "image_name": {"type": "string", "required": True, "description": "Target image name"},
            "slot_index": {"type": "integer", "required": False, "description": "Render slot index (0..32)"},
            "operation": {"type": "string", "required": False, "description": "Slot operation"},
        },
    },
}
