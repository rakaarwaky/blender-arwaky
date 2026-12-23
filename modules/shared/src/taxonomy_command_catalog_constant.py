"""Canonical command catalog mapping action names to capability contracts."""

from __future__ import annotations

from typing import Any, Final

CommandSpec = dict[str, Any]

COMMAND_CATALOG: Final[dict[str, CommandSpec]] = {
    # Scene Domain (via layout module)
    "get_scene_info": {
        "description": "Get detailed information about the current Blender scene",
        "capability": "ILayoutAggregate.get_scene_info",
        "parameters": {},
        "domain": "layout",
        "returns": "GetSceneInfoResponseIO",
    },
    "cleanup_scene": {
        "description": "Remove objects from the scene by mode",
        "capability": "ILayoutAggregate.cleanup_scene",
        "parameters": {"mode": "Cleanup mode: 'all', 'objects', 'meshes'"},
        "domain": "layout",
        "returns": "CleanupSceneResponseIO",
    },
    # Object Domain (via layout module)
    "get_object_info": {
        "description": "Get detailed information about a specific object",
        "capability": "ILayoutAggregate.get_object_info",
        "parameters": {"object_name": "The name of the object"},
        "domain": "layout",
        "returns": "GetObjectInfoResponseIO",
    },
    "place_asset": {
        "description": "Place an imported asset into the scene",
        "capability": "ILayoutAggregate.place_asset",
        "parameters": {
            "asset_ref": "Exact Blender object name resolved from an imported asset (legacy aliases: asset_id, name)",
            "location": "[x, y, z] coordinates",
            "rotation": "[x, y, z] Euler angles",
            "scale": "[x, y, z] scale factors",
        },
        "domain": "layout",
        "returns": "PlaceAssetResponseIO",
    },
    "delete_object": {
        "description": "Delete object from scene",
        "capability": "ILayoutAggregate.delete_object",
        "parameters": {"object_name": "Name of object to delete"},
        "domain": "layout",
        "returns": "DeleteObjectResponseIO",
    },
    # Render Domain
    "get_viewport_screenshot": {
        "description": "Capture a screenshot of the current Blender 3D viewport",
        "capability": "RenderOperateProtocol.get_viewport_screenshot",
        "parameters": {"max_size": "Maximum size in pixels (default: 800)"},
        "domain": "viewport",
        "returns": "ScreenshotResponseIO",
    },
    "render": {
        "description": "Execute full frame render to file",
        "capability": "RenderOperateProtocol.render",
        "parameters": {
            "output_path": "Path to save the rendered image",
            "resolution_x": "Width in pixels",
            "resolution_y": "Height in pixels",
        },
        "domain": "render",
        "returns": "RenderResponseIO",
    },
    # Import/Export Domain
    "import_glb": {
        "description": "Import a GLB/GLTF model",
        "capability": "ImportExportProtocol.import_glb",
        "parameters": {"file_path": "Absolute path to GLB file"},
        "domain": "io",
        "returns": "ImportGlbResponseIO",
    },
    "export_model": {
        "description": "Export model to file",
        "capability": "ImportExportProtocol.export_model",
        "parameters": {
            "object_name": "Name of object to export",
            "file_path": "Target file path",
            "export_format": "glb, obj, etc.",
        },
        "domain": "io",
        "returns": "ExportModelResponseIO",
    },
    # Rigging Domain
    "inspect_armature": {
        "description": "Inspect a bounded armature bone hierarchy and pose summary",
        "capability": "IRiggingArmatureProtocol.inspect_armature",
        "parameters": {"object_name": "Target armature object name", "limit": "Maximum bones to inspect (1..1000)"},
        "domain": "rigging",
        "returns": "ArmatureStateVO",
    },
    "create_armature": {
        "description": "Create a bounded armature object with an optional initial bone",
        "capability": "IRiggingArmatureProtocol.create_armature",
        "parameters": {"armature_name": "Armature object name", "bone_name": "Optional initial bone name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "configure_edit_bone": {
        "description": "Add, rename, parent, extrude, subdivide, symmetrize, or remove an EditBone",
        "capability": "IRiggingArmatureProtocol.configure_edit_bone",
        "parameters": {
            "armature_name": "Armature object name",
            "bone_name": "Bone name",
            "operation": "Edit operation",
        },
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "configure_bone_collection": {
        "description": "Create, rename, toggle visibility, or remove an armature BoneCollection",
        "capability": "IRiggingBoneCollectionProtocol.configure_bone_collection",
        "parameters": {"armature_name": "Armature object name", "collection_name": "Collection name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "assign_bone_to_collection": {
        "description": "Assign or unassign bones in an armature BoneCollection",
        "capability": "IRiggingBoneCollectionProtocol.assign_bone_to_collection",
        "parameters": {"armature_name": "Armature object name", "collection_name": "Collection name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "set_bone_color": {
        "description": "Configure BoneColor palette or custom RGB display color",
        "capability": "IRiggingBoneCollectionProtocol.set_bone_color",
        "parameters": {"armature_name": "Armature object name", "bone_name": "Bone name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "set_pose_bone_transform": {
        "description": "Set a bounded transform on one named pose bone",
        "capability": "IRiggingPoseProtocol.set_pose_bone_transform",
        "parameters": {"armature_name": "Armature object name", "bone_name": "Pose bone name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "reset_pose": {
        "description": "Reset pose transforms to rest pose for one bone or the entire armature",
        "capability": "IRiggingPoseProtocol.reset_pose",
        "parameters": {"armature_name": "Armature object name", "bone_name": "Optional pose bone name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "apply_pose_library": {
        "description": "Apply or blend a named pose library action onto an armature",
        "capability": "IRiggingPoseProtocol.apply_pose_library",
        "parameters": {"armature_name": "Armature object name", "pose_asset_name": "Pose library action name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "configure_bone_constraint": {
        "description": "Create, update, or remove one allow-listed bone constraint",
        "capability": "IRiggingConstraintProtocol.configure_bone_constraint",
        "parameters": {
            "armature_name": "Armature object name",
            "bone_name": "Pose bone name",
            "constraint_type": "Allow-listed constraint type",
            "enabled": "Enable or remove constraint",
        },
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "configure_shape_key": {
        "description": "Create, update, or remove one bounded mesh shape key",
        "capability": "IRiggingShapeKeyProtocol.configure_shape_key",
        "parameters": {
            "object_name": "Mesh object name",
            "shape_key_name": "Shape key name",
            "enabled": "Enable or remove shape key",
        },
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    "get_deformation_state": {
        "description": "Inspect bounded deformation modifiers, constraints, and shape keys",
        "capability": "IRiggingDeformationProtocol.get_deformation_state",
        "parameters": {"object_name": "Mesh object name"},
        "domain": "rigging",
        "returns": "DeformationStateVO",
    },
    "bind_armature_modifier": {
        "description": "Explicitly bind, configure, or unbind an ArmatureModifier on a mesh object",
        "capability": "IRiggingDeformationProtocol.bind_armature_modifier",
        "parameters": {"object_name": "Mesh object name", "armature_name": "Armature object name"},
        "domain": "rigging",
        "returns": "RiggingMutationVO",
    },
    # Infrastructure
    "execute_blender_code": {
        "description": "Execute arbitrary Python code in Blender",
        "capability": "BlenderPort.execute_blender_code",
        "parameters": {"code": "The Python code to execute"},
        "domain": "infrastructure",
        "returns": "Execution output string",
    },
}

ACTION_NAMES: Final[list[str]] = list(COMMAND_CATALOG.keys())
