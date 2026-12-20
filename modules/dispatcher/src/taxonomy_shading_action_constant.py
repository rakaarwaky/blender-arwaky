"""Dispatcher taxonomy — Shading action schema constants."""

from __future__ import annotations

SHADING_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "duplicate_material": {
        "description": "Duplicate an existing material data-block",
        "parameters": {
            "source_name": {"type": "string", "required": True},
            "material_name": {"type": "string", "required": True},
        },
    },
    "delete_material": {
        "description": "Delete an existing material data-block",
        "parameters": {
            "material_name": {"type": "string", "required": True},
        },
    },
    "list_materials": {
        "description": "List material data-blocks in the current scene",
        "parameters": {
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "add_material_slot": {
        "description": "Append a material slot to a supported Blender object",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "material_name": {"type": "string", "required": False},
        },
    },
    "assign_material_to_faces": {
        "description": "Assign a material to specific polygon face indices on a mesh object",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "material_name": {"type": "string", "required": True},
            "face_indices": {"type": "array[number]", "required": True},
            "slot_index": {"type": "integer", "required": False},
        },
    },
    "get_shader_graph": {
        "description": "Inspect nodes and links in a material ShaderNodeTree",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "add_shader_node": {
        "description": "Add an allowlisted ShaderNode* to a material node tree",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "node_type": {"type": "string", "required": True},
            "node_name": {"type": "string", "required": False},
        },
    },
    "link_shader_nodes": {
        "description": "Link two shader node sockets in a material node tree",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "from_node": {"type": "string", "required": True},
            "from_socket": {"type": "string", "required": True},
            "to_node": {"type": "string", "required": True},
            "to_socket": {"type": "string", "required": True},
        },
    },
    "remove_shader_node": {
        "description": "Remove a node from a material shader node tree",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "node_name": {"type": "string", "required": True},
        },
    },
    "configure_principled_bsdf": {
        "description": "Configure bounded physical parameters on a material Principled BSDF",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "base_color": {"type": "array[number]", "required": False},
            "metallic": {"type": "number", "required": False},
            "roughness": {"type": "number", "required": False},
            "ior": {"type": "number", "required": False},
            "transmission_weight": {"type": "number", "required": False},
        },
    },
    "set_emission_shader": {
        "description": "Configure emission color and strength on a material surface shader",
        "parameters": {
            "material_name": {"type": "string", "required": True},
            "emission_color": {"type": "array[number]", "required": False},
            "emission_strength": {"type": "number", "required": False},
        },
    },
    "set_light_linking": {
        "description": "Configure receiver or blocker light-linking entry on a light object",
        "parameters": {
            "light_name": {"type": "string", "required": True},
            "target_name": {"type": "string", "required": True},
            "role": {"type": "string", "required": False, "default": "RECEIVER", "enum": ["RECEIVER", "BLOCKER"]},
            "link_state": {"type": "string", "required": False, "default": "INCLUDE", "enum": ["INCLUDE", "EXCLUDE"]},
        },
    },
    "get_light_linking": {
        "description": "Inspect receiver and blocker light-linking entries on a light object",
        "parameters": {
            "light_name": {"type": "string", "required": True},
        },
    },
}
