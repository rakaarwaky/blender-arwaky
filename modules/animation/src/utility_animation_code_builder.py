"""Animation utility: stateless Blender Python code builders.

Provides pure, standalone code-generation functions for FR-Animation-001..008
(and shared animation helpers) without classes or gateway I/O.
"""

from __future__ import annotations

import json

from modules.animation.src.taxonomy_animation_constant import (
    SCENE_OBJECT_SENTINEL,
)


def build_get_state_code(object_name: str, limit: int) -> str:
    """Build Blender Python code for FR-Animation-001 state inspection."""
    return """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
action = obj.animation_data.action if obj.animation_data and obj.animation_data.action else None
curves = []
if action:
    for curve in list(action.fcurves)[:__LIMIT__]:
        points = [{"frame": point.co.x, "value": point.co.y, "index": curve.array_index}
                  for point in list(curve.keyframe_points)[:__LIMIT__]]
        curves.append({"data_path": curve.data_path, "array_index": curve.array_index,
                       "keyframes": points})
scene = bpy.context.scene
result = {"object_name": obj.name, "action_name": action.name if action else None,
          "frame_start": int(scene.frame_start), "frame_end": int(scene.frame_end),
          "current_frame": int(scene.frame_current), "curves": curves}
""".replace("__OBJECT_NAME__", json.dumps(object_name)).replace("__LIMIT__", str(limit))


def build_list_actions_code(armature_name: str | None, limit: int) -> str:
    """Build Blender Python code for FR-Animation-001 action listing."""
    return """
import bpy
armature = bpy.data.objects.get(__ARMATURE_NAME__) if __ARMATURE_NAME__ else None
if __ARMATURE_NAME__ and (armature is None or armature.type != "ARMATURE"):
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
referenced = set()
if armature is not None and armature.animation_data:
    active = armature.animation_data.action
    if active is not None:
        referenced.add(active.name)
    for track in armature.animation_data.nla_tracks:
        for strip in track.strips:
            if strip.action is not None:
                referenced.add(strip.action.name)
items = []
for action in list(bpy.data.actions)[:__LIMIT__]:
    if armature is not None and action.name not in referenced:
        continue
    items.append({"name": action.name, "frame_start": float(action.frame_range[0]),
                  "frame_end": float(action.frame_range[1]), "curve_count": len(action.fcurves),
                  "slot_count": len(action.slots) if hasattr(action, "slots") else 0})
result = {"actions": items}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name or "")).replace("__LIMIT__", str(limit))


def build_insert_keyframe_code(object_name: str, frame: int, data_path: str, index: int | None) -> str:
    """Build Blender Python code for FR-Animation-002 object keyframe insertion."""
    index_code = "None" if index is None else str(index)
    return (
        """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
bpy.context.scene.frame_set(__FRAME__)
obj.keyframe_insert(data_path=__DATA_PATH__, index=__INDEX__, frame=__FRAME__)
result = {"object_name": obj.name, "data_path": __DATA_PATH__, "frame": __FRAME__, "changed": True}
""".replace("__OBJECT_NAME__", json.dumps(object_name))
        .replace("__DATA_PATH__", json.dumps(data_path))
        .replace("__INDEX__", index_code)
        .replace("__FRAME__", str(frame))
    )


def build_insert_pose_bone_keyframe_code(
    armature_name: str, bone_name: str, frame: int, data_path: str, index: int | None
) -> str:
    """Build Blender Python code for FR-Animation-002 pose bone keyframe insertion."""
    index_code = "-1" if index is None else str(index)
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
pose_bone = obj.pose.bones.get(__BONE_NAME__)
if pose_bone is None:
    raise ValueError("Pose bone not found: " + __BONE_NAME__)
bpy.context.scene.frame_set(__FRAME__)
pose_bone.keyframe_insert(data_path=__DATA_PATH__, index=__INDEX__, frame=__FRAME__)
result = {"armature_name": obj.name, "bone_name": pose_bone.name,
          "data_path": __DATA_PATH__, "frame": __FRAME__, "index": __INDEX__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__BONE_NAME__", json.dumps(bone_name))
        .replace("__DATA_PATH__", json.dumps(data_path))
        .replace("__FRAME__", str(frame))
        .replace("__INDEX__", index_code)
    )


def build_shape_key_keyframe_code(mesh_name: str, shape_key_name: str, value: float, frame: int) -> str:
    """Build Blender Python code for FR-Animation-002 shape key keyframe insertion."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__MESH_NAME__)
if obj is None or obj.type != "MESH" or obj.data.shape_keys is None:
    raise ValueError("Mesh with shape keys not found: " + __MESH_NAME__)
key = obj.data.shape_keys.key_blocks.get(__SHAPE_KEY_NAME__)
if key is None:
    raise ValueError("Shape key not found: " + __SHAPE_KEY_NAME__)
bpy.context.scene.frame_set(__FRAME__)
key.value = __VALUE__
key.keyframe_insert(data_path="value", frame=__FRAME__)
result = {"mesh_name": obj.name, "shape_key_name": key.name, "value": float(key.value), "frame": __FRAME__, "changed": True}
""".replace("__MESH_NAME__", json.dumps(mesh_name))
        .replace("__SHAPE_KEY_NAME__", json.dumps(shape_key_name))
        .replace("__VALUE__", str(value))
        .replace("__FRAME__", str(frame))
    )


def build_set_timeline_code(frame_start: int, frame_end: int, current_frame: int) -> str:
    """Build Blender Python code for FR-Animation-003 timeline configuration."""
    return (
        """
import bpy
scene = bpy.context.scene
scene.frame_start = __START__
scene.frame_end = __END__
scene.frame_set(__CURRENT__)
result = {"object_name": __SCENE_SENTINEL__, "frame_start": scene.frame_start,
          "frame_end": scene.frame_end, "current_frame": scene.frame_current}
""".replace("__START__", str(frame_start))
        .replace("__END__", str(frame_end))
        .replace("__CURRENT__", str(current_frame))
        .replace("__SCENE_SENTINEL__", json.dumps(SCENE_OBJECT_SENTINEL))
    )


def build_create_nla_track_code(armature_name: str, track_name: str, is_solo: bool, is_muted: bool) -> str:
    """Build Blender Python code for FR-Animation-004 NLA track creation."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
changed = track is None
if track is None:
    track = obj.animation_data.nla_tracks.new()
    track.name = __TRACK_NAME__
track.is_solo = __IS_SOLO__
track.mute = __IS_MUTED__
result = {"armature_name": obj.name, "track_name": track.name, "strip_count": len(track.strips), "is_solo": bool(track.is_solo), "is_muted": bool(track.mute), "changed": changed}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__IS_SOLO__", str(bool(is_solo)))
        .replace("__IS_MUTED__", str(bool(is_muted)))
    )


def build_add_nla_strip_code(
    armature_name: str,
    track_name: str,
    action_name: str,
    strip_name: str,
    frame_start: int,
    scale: float,
    repeat: float,
    blend_in: float,
    blend_out: float,
    influence: float,
    blend_type: str,
    extrapolation: str,
    reverse: bool,
) -> str:
    """Build Blender Python code for FR-Animation-004 adding an NLA strip."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
if track is None:
    raise ValueError("NLA track not found: " + __TRACK_NAME__)
action = bpy.data.actions.get(__ACTION_NAME__)
if action is None:
    raise ValueError("Action not found: " + __ACTION_NAME__)
if any(item.name == __STRIP_NAME__ for item in track.strips):
    raise ValueError("NLA strip already exists: " + __STRIP_NAME__)
strip = track.strips.new(__STRIP_NAME__, __FRAME_START__, action)
strip.scale = __SCALE__
strip.repeat = __REPEAT__
strip.blend_in = __BLEND_IN__
strip.blend_out = __BLEND_OUT__
strip.influence = __INFLUENCE__
strip.blend_type = __BLEND_TYPE__
strip.extrapolation = __EXTRAPOLATION__
strip.use_reverse = __REVERSED__
result = {"armature_name": obj.name, "track_name": track.name, "strip_name": strip.name, "action_name": strip.action.name, "frame_start": float(strip.frame_start), "frame_end": float(strip.frame_end), "scale": float(strip.scale), "repeat": float(strip.repeat), "blend_in": float(strip.blend_in), "blend_out": float(strip.blend_out), "influence": float(strip.influence), "blend_type": strip.blend_type, "extrapolation": strip.extrapolation, "reversed": bool(strip.use_reverse), "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__ACTION_NAME__", json.dumps(action_name))
        .replace("__STRIP_NAME__", json.dumps(strip_name))
        .replace("__FRAME_START__", str(frame_start))
        .replace("__SCALE__", str(scale))
        .replace("__REPEAT__", str(repeat))
        .replace("__BLEND_IN__", str(blend_in))
        .replace("__BLEND_OUT__", str(blend_out))
        .replace("__INFLUENCE__", str(influence))
        .replace("__BLEND_TYPE__", json.dumps(blend_type))
        .replace("__EXTRAPOLATION__", json.dumps(extrapolation))
        .replace("__REVERSED__", str(bool(reverse)))
    )


def build_set_nla_strip_code(
    armature_name: str,
    track_name: str,
    strip_name: str,
    assignments: list[str],
) -> str:
    """Build Blender Python code for FR-Animation-004 updating an NLA strip."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
if track is None:
    raise ValueError("NLA track not found: " + __TRACK_NAME__)
strip = next((item for item in track.strips if item.name == __STRIP_NAME__), None)
if strip is None:
    raise ValueError("NLA strip not found: " + __STRIP_NAME__)
__ASSIGNMENTS__
if strip.influence < 0.0 or strip.influence > 1.0:
    raise ValueError("influence must be between 0 and 1")
result = {"armature_name": obj.name, "track_name": track.name, "strip_name": strip.name, "action_name": strip.action.name if strip.action else "", "frame_start": float(strip.frame_start), "frame_end": float(strip.frame_end), "scale": float(strip.scale), "repeat": float(strip.repeat), "blend_in": float(strip.blend_in), "blend_out": float(strip.blend_out), "influence": float(strip.influence), "blend_type": strip.blend_type, "extrapolation": strip.extrapolation, "reversed": bool(strip.use_reverse), "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__STRIP_NAME__", json.dumps(strip_name))
        .replace("__ASSIGNMENTS__", "\n".join(assignments))
    )


def build_remove_nla_strip_code(armature_name: str, track_name: str, strip_name: str) -> str:
    """Build Blender Python code for FR-Animation-004 removing an NLA strip."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
if track is None:
    raise ValueError("NLA track not found: " + __TRACK_NAME__)
strip = next((item for item in track.strips if item.name == __STRIP_NAME__), None)
if strip is None:
    raise ValueError("NLA strip not found: " + __STRIP_NAME__)
track.strips.remove(strip)
result = {"armature_name": obj.name, "track_name": track.name, "strip_name": __STRIP_NAME__, "changed": True, "removed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__STRIP_NAME__", json.dumps(strip_name))
    )


def build_set_animation_layer_code(
    armature_name: str,
    track_name: str,
    assignments: list[str],
    blend_type: str | None,
    influence: float | None,
    is_solo: bool | None,
    is_muted: bool | None,
) -> str:
    """Build Blender Python code for FR-Animation-005 NLA layer configuration."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
if track is None:
    raise ValueError("NLA track not found: " + __TRACK_NAME__)
for strip in track.strips:
    __ASSIGNMENTS__
result = {"armature_name": obj.name, "track_name": track.name, "blend_type": __BLEND_TYPE__, "influence": __INFLUENCE__, "is_solo": __IS_SOLO__, "is_muted": __IS_MUTED__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__ASSIGNMENTS__", "\n    ".join(assignments))
        .replace("__BLEND_TYPE__", json.dumps(blend_type) if blend_type is not None else "None")
        .replace("__INFLUENCE__", str(influence) if influence is not None else "None")
        .replace("__IS_SOLO__", str(is_solo) if is_solo is not None else "None")
        .replace("__IS_MUTED__", str(is_muted) if is_muted is not None else "None")
    )


def build_set_animation_mask_code(
    armature_name: str,
    track_name: str,
    strip_name: str,
    bone_names: list[str],
) -> str:
    """Build Blender Python code for FR-Animation-005 NLA bone mask configuration."""
    return (
        """
import bpy, json  # keep `json` unshadowed inside generated snippet
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
track = next((item for item in obj.animation_data.nla_tracks if item.name == __TRACK_NAME__), None)
if track is None:
    raise ValueError("NLA track not found: " + __TRACK_NAME__)
strip = next((item for item in track.strips if item.name == __STRIP_NAME__), None)
if strip is None:
    raise ValueError("NLA strip not found: " + __STRIP_NAME__)
for name in __BONE_NAMES__:
    if obj.pose.bones.get(name) is None:
        raise ValueError("Pose bone not found: " + name)
metadata = json.loads(obj.get("arwaky_nla_masks", "{}"))
metadata[__MASK_KEY__] = __BONE_NAMES__
obj["arwaky_nla_masks"] = json.dumps(metadata, separators=(",", ":"))
result = {"armature_name": obj.name, "track_name": track.name, "strip_name": strip.name, "bone_names": __BONE_NAMES__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__TRACK_NAME__", json.dumps(track_name))
        .replace("__STRIP_NAME__", json.dumps(strip_name))
        .replace("__BONE_NAMES__", json.dumps(bone_names))
        .replace("__MASK_KEY__", json.dumps(f"{track_name}:{strip_name}"))
    )


def build_bake_nla_assembly_code(
    armature_name: str,
    frame_start: int,
    frame_end: int,
    step: int,
    output_action: str,
    clear_constraints: bool,
    clear_nla: bool,
) -> str:
    """Build Blender Python code for FR-Animation-006 NLA baking."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
for candidate in list(bpy.context.selected_objects):
    candidate.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
prior_mode = obj.mode
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
prior_selection = [bone.name for bone in obj.pose.bones if bone.selected]
bpy.ops.pose.select_all(action="SELECT")
obj.animation_data.action = None
before_actions = set(bpy.data.actions.keys())
bpy.ops.nla.bake(frame_start=__FRAME_START__, frame_end=__FRAME_END__, step=__STEP__, only_selected=True, visual_keying=True, clear_constraints=__CLEAR_CONSTRAINTS__, clear_parents=False, use_current_action=False, clean_curves=False, bake_types={"POSE"}, channel_types={"LOCATION", "ROTATION", "SCALE", "PROPS"})
created = [action for action in bpy.data.actions if action.name not in before_actions]
baked = obj.animation_data.action or (created[-1] if created else None)
if baked is None:
    raise RuntimeError("NLA bake did not create an Action")
baked.name = __OUTPUT_ACTION__
obj.animation_data.action = baked
if __CLEAR_NLA__:
    for track in list(obj.animation_data.nla_tracks):
        obj.animation_data.nla_tracks.remove(track)
restored = [name for name in prior_selection if obj.pose.bones.get(name) is not None]
if restored:
    bpy.ops.pose.select_all(action="DESELECT")
    for name in restored:
        obj.pose.bones[name].select = True
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode=prior_mode)
curves = list(baked.fcurves) if hasattr(baked, "fcurves") else [curve for layer in baked.layers for strip in layer.strips for bag in getattr(strip, "channelbags", []) for curve in bag.fcurves]
result = {"armature_name": obj.name, "output_action": baked.name, "frame_start": __FRAME_START__, "frame_end": __FRAME_END__, "step": __STEP__, "keyframe_count": sum(len(curve.keyframe_points) for curve in curves), "cleared_constraints": __CLEAR_CONSTRAINTS__, "cleared_nla": __CLEAR_NLA__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__FRAME_START__", str(frame_start))
        .replace("__FRAME_END__", str(frame_end))
        .replace("__STEP__", str(step))
        .replace("__OUTPUT_ACTION__", json.dumps(output_action))
        .replace("__CLEAR_CONSTRAINTS__", str(bool(clear_constraints)))
        .replace("__CLEAR_NLA__", str(bool(clear_nla)))
    )


def build_validate_nla_assembly_code(armature_name: str, limit: int) -> str:
    """Build Blender Python code for FR-Animation-006 NLA validation."""
    return """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
obj.animation_data_create()
tracks = list(obj.animation_data.nla_tracks)[:__LIMIT__]
strips = []
warnings = []
for track in tracks:
    for strip in list(track.strips)[:max(1, __LIMIT__ - len(strips))]:
        strips.append(strip)
        if strip.action is None:
            warnings.append("NLA strip has no Action: " + track.name + "/" + strip.name)
        if not 0.0 <= float(strip.influence) <= 1.0:
            warnings.append("NLA strip influence is out of bounds: " + track.name + "/" + strip.name)
        if strip.frame_end < strip.frame_start:
            warnings.append("NLA strip frame range is invalid: " + track.name + "/" + strip.name)
frame_values = [value for strip in strips for value in (float(strip.frame_start), float(strip.frame_end))]
result = {"armature_name": obj.name, "track_count": len(tracks), "strip_count": len(strips), "frame_start": min(frame_values) if frame_values else None, "frame_end": max(frame_values) if frame_values else None, "approved": bool(strips) and not warnings, "warnings": warnings}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name)).replace("__LIMIT__", str(limit))


def build_list_pose_assets_code(limit: int) -> str:
    """Build Blender Python code for FR-Animation-007 pose asset listing."""
    return """
import bpy
items = []
for action in list(bpy.data.actions)[:__LIMIT__]:
    if action.asset_data is None:
        continue
    items.append({"name": action.name, "is_pose_asset": True,
                  "frame_start": float(action.frame_range[0]),
                  "frame_end": float(action.frame_range[1]),
                  "catalog_id": getattr(action.asset_data, "catalog_id", None)})
result = {"assets": items}
""".replace("__LIMIT__", str(limit))


def build_create_pose_asset_code(armature_name: str, pose_name: str, catalog_path: str) -> str:
    """Build Blender Python code for FR-Animation-007 pose asset creation."""
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
if not hasattr(bpy.ops, "poselib") or not hasattr(bpy.ops.poselib, "create_pose_asset"):
    raise RuntimeError("poselib operators unavailable")
for candidate in list(bpy.context.selected_objects):
    candidate.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
prior_mode = obj.mode
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
bpy.ops.poselib.create_pose_asset(pose_name=__POSE_NAME__, catalog_path=__CATALOG_PATH__)
action = bpy.data.actions.get(__POSE_NAME__)
if action is None:
    action = obj.animation_data.action if obj.animation_data else None
if action is None:
    raise RuntimeError("Pose asset creation did not produce an Action")
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode=prior_mode)
result = {"name": action.name, "is_pose_asset": action.asset_data is not None,
          "frame_start": float(action.frame_range[0]), "frame_end": float(action.frame_range[1]),
          "catalog_id": getattr(action.asset_data, "catalog_id", None)}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__POSE_NAME__", json.dumps(pose_name))
        .replace("__CATALOG_PATH__", json.dumps(catalog_path))
    )


def build_apply_pose_asset_code(
    armature_name: str, asset_name: str, blend_factor: float, flipped: bool, blended: bool
) -> str:
    """Build Blender Python code for FR-Animation-007 pose asset apply/blend."""
    operator = "bpy.ops.poselib.blend_pose_asset" if blended else "bpy.ops.poselib.apply_pose_asset"
    return (
        """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
asset = bpy.data.actions.get(__ASSET_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError("Armature object not found: " + __ARMATURE_NAME__)
if asset is None or asset.asset_data is None:
    raise ValueError("Pose asset not found: " + __ASSET_NAME__)
if not hasattr(bpy.ops, "poselib") or not hasattr(bpy.ops.poselib, "apply_pose_asset"):
    raise RuntimeError("poselib operators unavailable")
for candidate in list(bpy.context.selected_objects):
    candidate.select_set(False)
obj.select_set(True)
bpy.context.view_layer.objects.active = obj
prior_mode = obj.mode
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode="POSE")
__OPERATOR__(asset_library_type="LOCAL", relative_asset_identifier=asset.name,
             blend_factor=__BLEND_FACTOR__, flipped=__FLIPPED__)
if prior_mode != "POSE":
    bpy.ops.object.mode_set(mode=prior_mode)
result = {"armature_name": obj.name, "asset_name": asset.name,
          "blend_factor": __BLEND_FACTOR__, "flipped": __FLIPPED__, "changed": True}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name))
        .replace("__ASSET_NAME__", json.dumps(asset_name))
        .replace("__OPERATOR__", operator)
        .replace("__BLEND_FACTOR__", str(blend_factor))
        .replace("__FLIPPED__", "True" if flipped else "False")
    )


def build_import_animation_code(source_path: str, selected_importer: str) -> str:
    """Build Blender Python code for FR-Animation-008 animation file import."""
    operator = "bpy.ops.import_scene.fbx" if selected_importer == "fbx" else "bpy.ops.import_anim.bvh"
    return (
        """
import bpy
before_objects = set(bpy.data.objects.keys())
before_actions = set(bpy.data.actions.keys())
__OPERATOR__(filepath=__SOURCE_PATH__)
after_objects = [name for name in bpy.data.objects.keys() if name not in before_objects]
after_actions = [name for name in bpy.data.actions.keys() if name not in before_actions]
result = {"source_path": __SOURCE_PATH__, "importer": __IMPORTER__,
          "imported_objects": after_objects, "action_names": after_actions, "warnings": []}
""".replace("__OPERATOR__", operator)
        .replace("__SOURCE_PATH__", json.dumps(source_path))
        .replace("__IMPORTER__", json.dumps(selected_importer))
    )


def build_link_action_code(armature_name: str, action_name: str) -> str:
    """Build Blender Python code for FR-Animation-008 action-to-armature linking."""
    return """
import bpy
obj = bpy.data.objects.get(__ARMATURE_NAME__)
if obj is None or obj.type != "ARMATURE":
    raise ValueError(f"Armature object not found: {__ARMATURE_NAME__}")
action = bpy.data.actions.get(__ACTION_NAME__)
if action is None:
    raise ValueError(f"Action not found: {__ACTION_NAME__}")
obj.animation_data_create()
previous = obj.animation_data.action.name if obj.animation_data.action else None
changed = previous != action.name
obj.animation_data.action = action
result = {"armature_name": obj.name, "action_name": action.name,
          "previous_action_name": previous, "changed": changed}
""".replace("__ARMATURE_NAME__", json.dumps(armature_name)).replace("__ACTION_NAME__", json.dumps(action_name))
