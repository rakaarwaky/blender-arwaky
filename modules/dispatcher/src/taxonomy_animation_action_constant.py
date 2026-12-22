from __future__ import annotations

ANIMATION_ACTION_SCHEMAS: dict[str, dict[str, object]] = {
    "get_animation_state": {
        "description": "Inspect an object's bounded animation action, frame range, and F-curves",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "insert_object_keyframe": {
        "description": "Insert a bounded keyframe for an object's location, rotation, or scale",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "frame": {"type": "integer", "required": True},
            "data_path": {
                "type": "string",
                "required": True,
                "enum": ["location", "rotation_euler", "scale"],
            },
            "index": {"type": "integer", "required": False},
        },
    },
    "insert_pose_bone_keyframe": {
        "description": "Insert a native keyframe on an armature pose bone transform",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "bone_name": {"type": "string", "required": True},
            "frame": {"type": "integer", "required": True},
            "data_path": {
                "type": "string",
                "required": True,
                "enum": ["location", "rotation_euler", "rotation_quaternion", "scale"],
            },
            "index": {"type": "integer", "required": False},
        },
    },
    "set_timeline_range": {
        "description": "Set the scene timeline frame range with bounded integer values",
        "parameters": {
            "frame_start": {"type": "integer", "required": True},
            "frame_end": {"type": "integer", "required": True},
            "current_frame": {"type": "integer", "required": False},
        },
    },
    "list_object_keyframes": {
        "description": "List an object's bounded F-curve keyframe points",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "list_animation_actions": {
        "description": "List native Blender Actions, optionally filtered to an armature's active Action",
        "parameters": {
            "armature_name": {"type": "string", "required": False},
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    "import_animation_file": {
        "description": "Import native FBX or BVH animation data and report imported objects and Actions",
        "parameters": {
            "source_path": {"type": "string", "required": True},
            "importer": {"type": "string", "required": False, "enum": ["fbx", "bvh"]},
        },
    },
    "link_action_to_armature": {
        "description": "Assign one existing native Blender Action to an armature",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "action_name": {"type": "string", "required": True},
        },
    },
    "list_pose_assets": {
        "description": "List native Blender pose assets available in the current file",
        "parameters": {"limit": {"type": "integer", "required": False, "default": 100}},
    },
    "create_pose_asset": {
        "description": "Create a native pose asset from the active Rigify armature pose",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "pose_name": {"type": "string", "required": True},
            "catalog_path": {"type": "string", "required": False},
        },
    },
    "apply_pose_asset": {
        "description": "Apply or mirror a native pose asset to a Rigify armature",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "asset_name": {"type": "string", "required": True},
            "blend_factor": {"type": "number", "required": False, "default": 1.0},
            "flipped": {"type": "boolean", "required": False, "default": False},
        },
    },
    "blend_pose_asset": {
        "description": "Blend a native pose asset into a Rigify armature",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "asset_name": {"type": "string", "required": True},
            "blend_factor": {"type": "number", "required": True},
            "flipped": {"type": "boolean", "required": False, "default": False},
        },
    },
    "set_shape_key_keyframe": {
        "description": "Set and keyframe one mesh shape key value at a bounded frame",
        "parameters": {
            "mesh_name": {"type": "string", "required": True},
            "shape_key_name": {"type": "string", "required": True},
            "value": {"type": "number", "required": True},
            "frame": {"type": "integer", "required": True},
        },
    },
    "create_nla_track": {
        "description": "Create or reuse a named native NLA track on an armature",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "is_solo": {"type": "boolean", "required": False, "default": False},
            "is_muted": {"type": "boolean", "required": False, "default": False},
        },
    },
    "add_nla_strip": {
        "description": "Add an existing Action to a native NLA track with bounded timing and blend settings",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "action_name": {"type": "string", "required": True},
            "strip_name": {"type": "string", "required": True},
            "frame_start": {"type": "number", "required": True},
            "scale": {"type": "number", "required": False, "default": 1.0},
            "repeat": {"type": "number", "required": False, "default": 1.0},
            "blend_in": {"type": "number", "required": False, "default": 0.0},
            "blend_out": {"type": "number", "required": False, "default": 0.0},
            "influence": {"type": "number", "required": False, "default": 1.0},
            "blend_type": {"type": "string", "required": False, "enum": ["REPLACE", "ADD", "SUBTRACT", "MULTIPLY"]},
            "extrapolation": {"type": "string", "required": False, "enum": ["NOTHING", "HOLD", "HOLD_FORWARD"]},
            "reversed": {"type": "boolean", "required": False, "default": False},
        },
    },
    "set_nla_strip": {
        "description": "Update bounded timing, influence, blend, and extrapolation settings on a native NLA strip",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "strip_name": {"type": "string", "required": True},
            "frame_start": {"type": "number", "required": False},
            "scale": {"type": "number", "required": False},
            "repeat": {"type": "number", "required": False},
            "blend_in": {"type": "number", "required": False},
            "blend_out": {"type": "number", "required": False},
            "influence": {"type": "number", "required": False},
            "blend_type": {"type": "string", "required": False, "enum": ["REPLACE", "ADD", "SUBTRACT", "MULTIPLY"]},
            "extrapolation": {"type": "string", "required": False, "enum": ["NOTHING", "HOLD", "HOLD_FORWARD"]},
            "reversed": {"type": "boolean", "required": False},
        },
    },
    "set_animation_layer": {
        "description": "Set NLA track mute, solo, and strip blend policy for a native animation layer",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "blend_type": {"type": "string", "required": False, "enum": ["REPLACE", "ADD", "SUBTRACT", "MULTIPLY"]},
            "influence": {"type": "number", "required": False},
            "is_solo": {"type": "boolean", "required": False},
            "is_muted": {"type": "boolean", "required": False},
        },
    },
    "set_animation_mask": {
        "description": "Set an explicit Rigify control-bone mask on a native NLA strip",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "strip_name": {"type": "string", "required": True},
            "bone_names": {"type": "array", "required": True},
        },
    },
    "remove_nla_strip": {
        "description": "Remove one named native NLA strip from an armature track",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "track_name": {"type": "string", "required": True},
            "strip_name": {"type": "string", "required": True},
        },
    },
    "bake_nla_assembly": {
        "description": "Bake the evaluated native NLA assembly into one editable Action",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "frame_start": {"type": "integer", "required": True},
            "frame_end": {"type": "integer", "required": True},
            "step": {"type": "integer", "required": False, "default": 1},
            "output_action": {"type": "string", "required": True},
            "clear_constraints": {"type": "boolean", "required": False, "default": False},
            "clear_nla": {"type": "boolean", "required": False, "default": False},
        },
    },
    "validate_nla_assembly": {
        "description": "Validate native NLA tracks, strips, Action linkage, frame ranges, and blend settings",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "limit": {"type": "integer", "required": False, "default": 100},
        },
    },
    # ─── Part B (FR-Animation-009) — Drivers & Expressions ───
    "add_driver": {
        "description": "Add a bounded expression-driven F-curve driver for one object data path",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "data_path": {"type": "string", "required": True},
            "driver_variable": {"type": "string", "required": False, "default": "var"},
            "target_object": {"type": "string", "required": False},
            "target_property": {"type": "string", "required": False},
        },
    },
    "copy_driver": {
        "description": "Copy an existing driver expression from one data path to another",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "source_data_path": {"type": "string", "required": True},
            "target_data_path": {"type": "string", "required": True},
        },
    },
    "remove_driver": {
        "description": "Remove an expression-driven driver from one object data path",
        "parameters": {
            "object_name": {"type": "string", "required": True},
            "data_path": {"type": "string", "required": True},
        },
    },
    # ─── Part B (FR-Animation-010) — Keying Sets ───
    "create_keying_set": {
        "description": "Create or reuse a named keying set on the active scene",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "keying_set_name": {"type": "string", "required": True},
        },
    },
    "add_keying_set_path": {
        "description": "Add one object data path to an existing keying set",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "keying_set_name": {"type": "string", "required": True},
            "path": {"type": "string", "required": True},
        },
    },
    "remove_keying_set": {
        "description": "Remove a named keying set from the active scene",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "keying_set_name": {"type": "string", "required": True},
        },
    },
    "export_keying_set": {
        "description": "Export one keying set definition to a local JSON path",
        "parameters": {
            "armature_name": {"type": "string", "required": True},
            "keying_set_name": {"type": "string", "required": True},
            "export_path": {"type": "string", "required": True},
        },
    },
    # ─── Part B (FR-Animation-011) — Action Layer & Slot ───
    "create_action_layer": {
        "description": "Create or reuse one named Action layer inside an Action",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "layer_name": {"type": "string", "required": True},
        },
    },
    "stash_action": {
        "description": "Stash one Action's channels into a new stashed Action copy",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "new_action_name": {"type": "string", "required": True},
        },
    },
    "create_action_slot": {
        "description": "Create or reuse one named channel slot inside an Action layer",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "slot_id": {"type": "string", "required": True},
        },
    },
    "move_slot_channels": {
        "description": "Move all F-curves from one Action slot into another Action's slot",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "slot_id": {"type": "string", "required": True},
            "target_action_name": {"type": "string", "required": True},
        },
    },
    # ─── Part B (FR-Animation-012) — Graph Editor & F-Curve Modifiers ───
    "smooth_fcurves": {
        "description": "Smooth F-curves with a bounded smoothing factor and iteration count",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "curve_names": {"type": "array[string]", "required": False},
            "factor": {"type": "number", "required": False, "default": 0.5},
            "iterations": {"type": "integer", "required": False, "default": 1},
        },
    },
    "decimate_fcurves": {
        "description": "Decimate F-curves to reduce keyframe density",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "curve_names": {"type": "array[string]", "required": False},
            "factor": {"type": "number", "required": False, "default": 0.5},
        },
    },
    "set_curve_easing": {
        "description": "Set the easing mode on all keyframes of one or more F-curves",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "curve_names": {"type": "array[string]", "required": False},
            "easing_type": {"type": "string", "required": True},
        },
    },
    "set_curve_interpolation": {
        "description": "Set the interpolation mode on all keyframes of one or more F-curves",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "curve_names": {"type": "array[string]", "required": False},
            "interpolation_type": {"type": "string", "required": True},
        },
    },
    "convert_samples": {
        "description": "Convert F-curves between samples and keyframe representation",
        "parameters": {
            "action_name": {"type": "string", "required": True},
            "curve_names": {"type": "array[string]", "required": False},
            "to_samples": {"type": "boolean", "required": False, "default": True},
        },
    },
}
