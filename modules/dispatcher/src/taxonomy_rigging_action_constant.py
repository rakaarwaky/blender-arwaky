"""Dispatcher taxonomy — rigging action schemas (FR-Rigging-001 through FR-Rigging-006)."""

from __future__ import annotations

RIGGING_ACTION_SCHEMAS: dict[str, dict[str, dict[str, object]]] = {
    "rigging": {
        "inspect_armature": {
            "description": "Inspect a bounded armature bone hierarchy and pose summary",
            "parameters": {
                "object_name": {"type": "string", "required": True},
                "limit": {"type": "integer", "required": False, "default": 100},
            },
        },
        "create_armature": {
            "description": "Create a bounded armature object with an optional initial bone",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": False},
                "head": {"type": "array[number]", "required": False},
                "tail": {"type": "array[number]", "required": False},
                "roll": {"type": "number", "required": False},
                "use_deform": {"type": "boolean", "required": False, "default": True},
            },
        },
        "configure_edit_bone": {
            "description": "Add, rename, parent, extrude, subdivide, symmetrize, or remove an EditBone",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": True},
                "operation": {
                    "type": "string",
                    "required": True,
                    "enum": ["add", "rename", "parent", "extrude", "subdivide", "symmetrize", "remove"],
                },
                "new_bone_name": {"type": "string", "required": False},
                "parent_name": {"type": "string", "required": False},
                "head": {"type": "array[number]", "required": False},
                "tail": {"type": "array[number]", "required": False},
                "roll": {"type": "number", "required": False},
                "use_deform": {"type": "boolean", "required": False, "default": True},
                "subdivide_cuts": {"type": "integer", "required": False, "default": 1},
            },
        },
        "configure_bone_collection": {
            "description": "Create, rename, toggle visibility, or remove an armature BoneCollection",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "collection_name": {"type": "string", "required": True},
                "operation": {
                    "type": "string",
                    "required": False,
                    "enum": ["create", "rename", "remove", "visibility"],
                },
                "new_collection_name": {"type": "string", "required": False},
                "is_visible": {"type": "boolean", "required": False, "default": True},
            },
        },
        "assign_bone_to_collection": {
            "description": "Assign or unassign one bone or a list of bones in an armature BoneCollection",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "collection_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": False, "oneOf": "bone_name or bone_names"},
                "bone_names": {"type": "array[string]", "required": False, "oneOf": "bone_name or bone_names"},
                "assign": {"type": "boolean", "required": False, "default": True},
            },
        },
        "set_bone_color": {
            "description": "Configure BoneColor palette or custom RGB display color",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": True},
                "palette": {"type": "string", "required": False},
                "custom_color": {"type": "array[number]", "required": False},
            },
        },
        "set_pose_bone_transform": {
            "description": "Set a bounded transform on one named pose bone",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": True},
                "location": {"type": "array[number]", "required": False},
                "rotation_euler": {"type": "array[number]", "required": False},
                "rotation_quaternion": {"type": "array[number]", "required": False},
                "rotation_axis_angle": {"type": "array[number]", "required": False},
                "scale": {"type": "array[number]", "required": False},
                "rotation_mode": {"type": "string", "required": False},
            },
        },
        "reset_pose": {
            "description": "Reset pose transforms to rest pose for one bone or the entire armature",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": False},
            },
        },
        "apply_pose_library": {
            "description": "Apply or blend a named pose library action onto an armature",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "pose_asset_name": {"type": "string", "required": True},
                "blend_factor": {"type": "number", "required": False, "default": 1.0},
            },
        },
        "configure_bone_constraint": {
            "description": "Create, update, or remove one allow-listed bone constraint",
            "parameters": {
                "armature_name": {"type": "string", "required": True},
                "bone_name": {"type": "string", "required": True},
                "constraint_type": {
                    "type": "string",
                    "required": True,
                    "enum": [
                        "COPY_LOCATION",
                        "COPY_ROTATION",
                        "COPY_SCALE",
                        "LIMIT_LOCATION",
                        "LIMIT_ROTATION",
                        "LIMIT_SCALE",
                        "TRACK_TO",
                        "DAMPED_TRACK",
                        "LOCKED_TRACK",
                        "IK",
                        "SPLINE_IK",
                        "STRETCH_TO",
                        "CHILD_OF",
                        "FOLLOW_PATH",
                        "ARMATURE",
                        "ACTION",
                    ],
                },
                "enabled": {"type": "boolean", "required": False, "default": True},
                "constraint_name": {"type": "string", "required": False},
                "target_object": {"type": "string", "required": False},
                "subtarget": {"type": "string", "required": False},
                "influence": {"type": "number", "required": False, "default": 1.0},
                "chain_count": {"type": "integer", "required": False},
                "pole_target": {"type": "string", "required": False},
                "pole_subtarget": {"type": "string", "required": False},
            },
        },
        "configure_shape_key": {
            "description": "Create, update, or remove one bounded mesh shape key",
            "parameters": {
                "object_name": {"type": "string", "required": True},
                "shape_key_name": {"type": "string", "required": True},
                "enabled": {"type": "boolean", "required": False, "default": True},
                "value": {"type": "number", "required": False},
                "slider_min": {"type": "number", "required": False},
                "slider_max": {"type": "number", "required": False},
            },
        },
        "get_deformation_state": {
            "description": "Inspect bounded deformation modifiers, constraints, and shape keys",
            "parameters": {
                "object_name": {"type": "string", "required": True},
            },
        },
        "bind_armature_modifier": {
            "description": "Explicitly bind, configure, or unbind an ArmatureModifier on a mesh object",
            "parameters": {
                "object_name": {"type": "string", "required": True},
                "armature_name": {
                    "type": "string",
                    "required": False,
                    "default": None,
                    "description": "Required when enabled is true; omitted when unbinding.",
                },
                "modifier_name": {"type": "string", "required": False},
                "enabled": {"type": "boolean", "required": False, "default": True},
                "use_vertex_groups": {"type": "boolean", "required": False, "default": True},
                "use_bone_envelopes": {"type": "boolean", "required": False, "default": False},
                "use_deform_preserve_volume": {"type": "boolean", "required": False, "default": False},
                "vertex_group": {"type": "string", "required": False},
                "invert_vertex_group": {"type": "boolean", "required": False, "default": False},
            },
        },
        "bind_character_to_rig": {
            "description": "Bind one character mesh to one existing armature through a bounded armature modifier",
            "parameters": {
                "character_object_name": {"type": "string", "required": True},
                "armature_name": {"type": "string", "required": True},
                "modifier_name": {"type": "string", "required": False},
                "replace_existing": {"type": "boolean", "required": False, "default": False},
            },
        },
        "create_rigify_metarig": {
            "description": "Create or reuse a validated Rigify human metarig and optionally bind a character mesh",
            "parameters": {
                "character_object_name": {"type": "string", "required": True},
                "armature_name": {"type": "string", "required": False},
                "preset": {"type": "string", "required": False, "enum": ["human"]},
                "bind_character": {"type": "boolean", "required": False, "default": True},
                "replace_existing": {"type": "boolean", "required": False, "default": False},
            },
        },
    },
}
