"""Rigging utility: stateless Blender Python code builders and pure validators."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence

from modules.shared.src.taxonomy_core_vo import PythonCode

from .taxonomy_rigging_constant import (
    ALLOWED_BONE_COLLECTION_OPERATIONS,
    ALLOWED_BONE_COLOR_PALETTES,
    ALLOWED_CONSTRAINT_TYPES,
    ALLOWED_EDIT_BONE_OPERATIONS,
    ALLOWED_ROTATION_MODES,
    MAX_ARMATURE_INSPECT_LIMIT,
    MAX_ARMATURE_MODIFIERS,
    MAX_BONE_CHILDREN,
    MAX_BONE_NAME_LENGTH,
    MAX_COLLECTION_NAME_LENGTH,
    MAX_CONSTRAINT_NAME_LENGTH,
    MAX_CONSTRAINTS_PER_BONE,
    MAX_IK_CHAIN_COUNT,
    MAX_POSE_BONES_INSPECT,
    MAX_POSE_LOCATION,
    MAX_POSE_SCALE,
    MAX_SHAPE_KEY_NAME_LENGTH,
    MAX_SHAPE_KEY_SLIDER,
    MAX_SHAPE_KEYS_INSPECT,
    MAX_SUBDIVIDE_CUTS,
    MAX_SUBTARGET_LENGTH,
    MAX_TOTAL_CONSTRAINTS,
)
from .taxonomy_rigging_vo import (
    RiggingArmatureRequestVO,
    RiggingBoneCollectionRequestVO,
    RiggingConstraintRequestVO,
    RiggingDeformationRequestVO,
    RiggingPoseRequestVO,
    RiggingShapeKeyRequestVO,
)


def validate_bounded_name(value: str | None, field_name: str, max_length: int = MAX_BONE_NAME_LENGTH) -> str:
    """Validate that a required name string is non-empty and within length bounds."""
    name = str(value or "").strip()
    if not name or len(name) > max_length:
        raise ValueError(f"{field_name} must be 1-{max_length} characters")
    return name


def validate_bounded_limit(value: int) -> int:
    """Validate armature inspection limit (1..1000)."""
    limit = int(value)
    if not 1 <= limit <= MAX_ARMATURE_INSPECT_LIMIT:
        raise ValueError(f"limit must be between 1 and {MAX_ARMATURE_INSPECT_LIMIT}")
    return limit


def validate_bounded_scalar(value: float, name: str, lower: float, upper: float) -> float:
    """Validate that a scalar is finite and within [lower, upper]."""
    scalar = float(value)
    if not math.isfinite(scalar) or not lower <= scalar <= upper:
        raise ValueError(f"{name} must be between {lower} and {upper}")
    return scalar


def validate_bounded_vector(
    value: Sequence[float] | None,
    name: str,
    lower: float,
    upper: float,
    *,
    length: int = 3,
) -> list[float] | None:
    """Validate an optional numeric vector of exact length with finite bounded components."""
    if value is None:
        return None
    if len(value) != length:
        raise ValueError(f"{name} must contain exactly {length} numbers")
    return [validate_bounded_scalar(item, name, lower, upper) for item in value]


def parse_rigging_gateway_result(raw: object) -> Mapping[str, object]:
    """Normalize gateway output (dict, ExecutionResult, or JSON stdout wrapper) to a mapping."""
    if hasattr(raw, "data") and not isinstance(raw, Mapping):
        raw = raw.data
    if isinstance(raw, str):
        parsed = json.loads(raw)
        if not isinstance(parsed, Mapping):
            raise RuntimeError("Gateway returned a non-object rigging result")
        return parsed
    if not isinstance(raw, Mapping):
        raise RuntimeError("Gateway returned a non-object rigging result")
    if raw.get("executed") is False:
        raise RuntimeError(str(raw.get("error") or "Gateway execution failed"))
    if "result" in raw and isinstance(raw["result"], str) and raw["result"].strip():
        parsed = json.loads(raw["result"])
        if not isinstance(parsed, Mapping):
            raise RuntimeError("Gateway returned a non-object rigging result")
        return parsed
    return raw


def build_inspect_armature_code(object_name: str, limit: int = 100) -> PythonCode:
    """Build Blender Python code for FR-Rigging-001 armature inspection."""
    name = validate_bounded_name(object_name, "object_name")
    bounded_limit = validate_bounded_limit(limit)
    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(name)})
if obj is None:
    raise ValueError(f"Armature object not found: {name}")
if obj.type != "ARMATURE":
    raise ValueError("inspect_armature requires an armature object")

bones = []
for bone in list(obj.data.bones)[:{bounded_limit}]:
    pose_bone = obj.pose.bones.get(bone.name)
    bones.append({{
        "name": bone.name,
        "parent": bone.parent.name if bone.parent else None,
        "children": [child.name for child in list(bone.children)[:{MAX_BONE_CHILDREN}]],
        "use_deform": bone.use_deform,
        "head": list(bone.head_local),
        "tail": list(bone.tail_local),
        "pose_location": list(pose_bone.location) if pose_bone else [0.0, 0.0, 0.0],
        "pose_rotation": list(pose_bone.rotation_euler) if pose_bone else [0.0, 0.0, 0.0],
        "pose_scale": list(pose_bone.scale) if pose_bone else [1.0, 1.0, 1.0],
    }})

result = {{"object_name": obj.name, "bone_count": len(obj.data.bones), "bones": bones}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_create_armature_code(request: RiggingArmatureRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-001 armature creation."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    bone_name = validate_bounded_name(request.bone_name, "bone_name") if request.bone_name else None
    head = validate_bounded_vector(request.head, "head", -MAX_POSE_LOCATION, MAX_POSE_LOCATION)
    tail = validate_bounded_vector(request.tail, "tail", -MAX_POSE_LOCATION, MAX_POSE_LOCATION)
    if head is not None and tail is not None and head == tail:
        raise ValueError("Zero-length bone is not allowed: head and tail must differ")
    roll = validate_bounded_scalar(request.roll, "roll", -math.tau * 10.0, math.tau * 10.0)
    code = f"""
import bpy
import json

armature_name = {json.dumps(armature_name)}
bone_name = {json.dumps(bone_name)}
head = {json.dumps(head or [0.0, 0.0, 0.0])}
tail = {json.dumps(tail or [0.0, 0.0, 1.0])}
roll = {json.dumps(roll)}
use_deform = {json.dumps(bool(request.use_deform))}

existing = bpy.data.objects.get(armature_name)
if existing is not None:
    if existing.type != "ARMATURE":
        raise ValueError(f"Object exists and is not an armature: {{armature_name}}")
    result = {{
        "object_name": existing.name,
        "changed": False,
        "operation": "create_armature",
        "message": "Armature already exists",
    }}
else:
    arm_data = bpy.data.armatures.new(name=armature_name)
    obj = bpy.data.objects.new(name=armature_name, object_data=arm_data)
    bpy.context.scene.collection.objects.link(obj)
    if bone_name is not None:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")
        edit_bone = arm_data.edit_bones.new(bone_name)
        edit_bone.head = head
        edit_bone.tail = tail
        edit_bone.roll = roll
        edit_bone.use_deform = use_deform
        bpy.ops.object.mode_set(mode="OBJECT")
    result = {{
        "object_name": obj.name,
        "changed": True,
        "operation": "create_armature",
        "bone_name": bone_name,
        "message": "Armature created",
    }}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_configure_edit_bone_code(request: RiggingArmatureRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-001 edit-bone operations."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_EDIT_BONE_OPERATIONS:
        raise ValueError(f"Unsupported edit bone operation: {operation}")
    bone_name = validate_bounded_name(request.bone_name, "bone_name")
    new_bone_name = (
        validate_bounded_name(request.new_bone_name, "new_bone_name") if request.new_bone_name is not None else None
    )
    parent_name = validate_bounded_name(request.parent_name, "parent_name") if request.parent_name is not None else None
    if parent_name is not None and parent_name == bone_name:
        raise ValueError("Bone cannot be its own parent (hierarchy cycle)")
    head = validate_bounded_vector(request.head, "head", -MAX_POSE_LOCATION, MAX_POSE_LOCATION)
    tail = validate_bounded_vector(request.tail, "tail", -MAX_POSE_LOCATION, MAX_POSE_LOCATION)
    if head is not None and tail is not None and head == tail:
        raise ValueError("Zero-length bone is not allowed: head and tail must differ")
    roll = validate_bounded_scalar(request.roll, "roll", -math.tau * 10.0, math.tau * 10.0)
    cuts = int(request.subdivide_cuts)
    if not 1 <= cuts <= MAX_SUBDIVIDE_CUTS:
        raise ValueError(f"subdivide_cuts must be between 1 and {MAX_SUBDIVIDE_CUTS}")

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("configure_edit_bone requires an armature object")

operation = {json.dumps(operation)}
bone_name = {json.dumps(bone_name)}
new_bone_name = {json.dumps(new_bone_name)}
parent_name = {json.dumps(parent_name)}
head = {json.dumps(head)}
tail = {json.dumps(tail)}
roll = {json.dumps(roll)}
use_deform = {json.dumps(bool(request.use_deform))}
cuts = {json.dumps(cuts)}

bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode="EDIT")
edit_bones = obj.data.edit_bones
changed = True

try:
    if operation == "add":
        if edit_bones.get(bone_name) is not None:
            raise ValueError(f"Bone already exists: {{bone_name}}")
        bone = edit_bones.new(bone_name)
        bone.head = head if head is not None else [0.0, 0.0, 0.0]
        bone.tail = tail if tail is not None else [0.0, 0.0, 1.0]
        if list(bone.head) == list(bone.tail):
            raise ValueError("Zero-length bone is not allowed")
        bone.roll = roll
        bone.use_deform = use_deform
        if parent_name is not None:
            parent_bone = edit_bones.get(parent_name)
            if parent_bone is None:
                raise ValueError(f"Parent bone not found: {{parent_name}}")
            bone.parent = parent_bone
    elif operation == "rename":
        bone = edit_bones.get(bone_name)
        if bone is None:
            raise ValueError(f"EditBone not found: {{bone_name}}")
        if not new_bone_name:
            raise ValueError("new_bone_name is required for rename")
        if edit_bones.get(new_bone_name) is not None and new_bone_name != bone_name:
            raise ValueError(f"Bone already exists: {{new_bone_name}}")
        bone.name = new_bone_name
        bone_name = bone.name
    elif operation == "parent":
        bone = edit_bones.get(bone_name)
        if bone is None:
            raise ValueError(f"EditBone not found: {{bone_name}}")
        if parent_name is None:
            bone.parent = None
        else:
            parent_bone = edit_bones.get(parent_name)
            if parent_bone is None:
                raise ValueError(f"Parent bone not found: {{parent_name}}")
            cursor = parent_bone
            while cursor is not None:
                if cursor == bone:
                    raise ValueError(f"Parent hierarchy cycle detected for bone: {{bone_name}}")
                cursor = cursor.parent
            bone.parent = parent_bone
    elif operation == "extrude":
        bone = edit_bones.get(bone_name)
        if bone is None:
            raise ValueError(f"EditBone not found: {{bone_name}}")
        extruded_name = new_bone_name or f"{{bone_name}}_extrude"
        new_bone = edit_bones.new(extruded_name)
        new_bone.head = list(bone.tail)
        new_bone.tail = tail if tail is not None else [bone.tail[0], bone.tail[1], bone.tail[2] + 1.0]
        if list(new_bone.head) == list(new_bone.tail):
            raise ValueError("Zero-length bone is not allowed")
        new_bone.parent = bone
        new_bone.use_deform = use_deform
        bone_name = new_bone.name
    elif operation == "subdivide":
        bone = edit_bones.get(bone_name)
        if bone is None:
            raise ValueError(f"EditBone not found: {{bone_name}}")
        for eb in edit_bones:
            eb.select = eb == bone
        bpy.ops.armature.subdivide(number_cuts=cuts)
    elif operation == "symmetrize":
        bone = edit_bones.get(bone_name)
        if bone is None:
            raise ValueError(f"EditBone not found: {{bone_name}}")
        for eb in edit_bones:
            eb.select = eb == bone
        bpy.ops.armature.symmetrize()
    elif operation == "remove":
        bone = edit_bones.get(bone_name)
        if bone is None:
            changed = False
        else:
            edit_bones.remove(bone)
finally:
    bpy.ops.object.mode_set(mode="OBJECT")

result = {{
    "object_name": obj.name,
    "changed": changed,
    "operation": f"configure_edit_bone:{{operation}}",
    "bone_name": bone_name,
    "message": f"EditBone {{operation}} completed",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_configure_bone_collection_code(request: RiggingBoneCollectionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-002 bone collection operations."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    collection_name = validate_bounded_name(
        request.collection_name, "collection_name", max_length=MAX_COLLECTION_NAME_LENGTH
    )
    operation = str(request.operation).strip().lower()
    if operation not in ALLOWED_BONE_COLLECTION_OPERATIONS:
        raise ValueError(f"Unsupported bone collection operation: {operation}")
    new_name = (
        validate_bounded_name(request.new_collection_name, "new_collection_name", max_length=MAX_COLLECTION_NAME_LENGTH)
        if request.new_collection_name is not None
        else None
    )

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("configure_bone_collection requires an armature object")

operation = {json.dumps(operation)}
collection_name = {json.dumps(collection_name)}
new_name = {json.dumps(new_name)}
is_visible = {json.dumps(bool(request.is_visible))}
collections = obj.data.collections
changed = False

if operation == "create":
    col = collections.get(collection_name)
    if col is None:
        col = collections.new(name=collection_name)
        changed = True
    if col.is_visible != is_visible:
        col.is_visible = is_visible
        changed = True
elif operation == "rename":
    col = collections.get(collection_name)
    if col is None:
        raise ValueError(f"BoneCollection not found: {{collection_name}}")
    if not new_name:
        raise ValueError("new_collection_name is required for rename")
    if col.name != new_name:
        col.name = new_name
        changed = True
    collection_name = col.name
elif operation == "visibility":
    col = collections.get(collection_name)
    if col is None:
        raise ValueError(f"BoneCollection not found: {{collection_name}}")
    if col.is_visible != is_visible:
        col.is_visible = is_visible
        changed = True
elif operation == "remove":
    col = collections.get(collection_name)
    if col is not None:
        collections.remove(col)
        changed = True

result = {{
    "object_name": obj.name,
    "changed": changed,
    "operation": f"configure_bone_collection:{{operation}}",
    "collection_name": collection_name,
    "message": f"BoneCollection {{operation}} completed",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_assign_bone_to_collection_code(request: RiggingBoneCollectionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-002 bone collection membership."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    collection_name = validate_bounded_name(
        request.collection_name, "collection_name", max_length=MAX_COLLECTION_NAME_LENGTH
    )
    raw_names = list(request.bone_names)
    if request.bone_name and request.bone_name not in raw_names:
        raw_names.append(request.bone_name)
    if not raw_names:
        raise ValueError("At least one bone_name or bone_names entry is required")
    bone_names = [validate_bounded_name(item, "bone_name") for item in raw_names]

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("assign_bone_to_collection requires an armature object")

col = obj.data.collections.get({json.dumps(collection_name)})
if col is None:
    raise ValueError(f"BoneCollection not found: {collection_name}")

assign = {json.dumps(bool(request.assign))}
bone_names = {json.dumps(bone_names)}
changed = False

for bname in bone_names:
    bone = obj.data.bones.get(bname)
    if bone is None:
        raise ValueError(f"Bone not found: {{bname}}")
    is_member = bone.name in [b.name for b in col.bones]
    if assign and not is_member:
        col.assign(bone)
        changed = True
    elif not assign and is_member:
        col.unassign(bone)
        changed = True

result = {{
    "object_name": obj.name,
    "changed": changed,
    "operation": "assign_bone_to_collection",
    "collection_name": col.name,
    "bone_name": bone_names[0] if len(bone_names) == 1 else None,
    "message": "Bone collection membership updated",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_set_bone_color_code(request: RiggingBoneCollectionRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-002 bone display color."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    bone_name = validate_bounded_name(request.bone_name, "bone_name")
    palette = str(request.palette or "DEFAULT").strip().upper()
    if palette not in ALLOWED_BONE_COLOR_PALETTES:
        raise ValueError(f"Unsupported bone color palette: {palette}")
    custom_color = validate_bounded_vector(request.custom_color, "custom_color", 0.0, 1.0, length=3)
    if palette == "CUSTOM" and custom_color is None:
        raise ValueError("custom_color [r, g, b] is required when palette is CUSTOM")

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("set_bone_color requires an armature object")

bone = obj.data.bones.get({json.dumps(bone_name)})
if bone is None:
    raise ValueError(f"Bone not found: {bone_name}")

palette = {json.dumps(palette)}
custom_color = {json.dumps(custom_color)}
bone.color.palette = palette
if custom_color is not None and hasattr(bone.color, "custom"):
    bone.color.custom.normal = custom_color

result = {{
    "object_name": obj.name,
    "changed": True,
    "operation": "set_bone_color",
    "bone_name": bone.name,
    "message": "Bone color updated",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_set_pose_bone_transform_code(request: RiggingPoseRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-003 pose bone transform."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    bone_name = validate_bounded_name(request.bone_name, "bone_name")
    location = validate_bounded_vector(request.location, "location", -MAX_POSE_LOCATION, MAX_POSE_LOCATION)
    rotation_euler = validate_bounded_vector(
        request.rotation_euler, "rotation_euler", -math.tau * 1000.0, math.tau * 1000.0
    )
    rotation_quaternion = validate_bounded_vector(
        request.rotation_quaternion, "rotation_quaternion", -1000.0, 1000.0, length=4
    )
    rotation_axis_angle = validate_bounded_vector(
        request.rotation_axis_angle, "rotation_axis_angle", -math.tau * 1000.0, math.tau * 1000.0, length=4
    )
    scale = validate_bounded_vector(request.scale, "scale", -MAX_POSE_SCALE, MAX_POSE_SCALE)

    rotation_mode = str(request.rotation_mode).strip().upper() if request.rotation_mode is not None else None
    if rotation_mode is not None and rotation_mode not in ALLOWED_ROTATION_MODES:
        raise ValueError(f"Unsupported rotation_mode: {rotation_mode}")

    if (
        location is None
        and rotation_euler is None
        and rotation_quaternion is None
        and rotation_axis_angle is None
        and scale is None
        and rotation_mode is None
    ):
        raise ValueError("at least one pose transform vector is required")

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("set_pose_bone_transform requires an armature object")

pose_bone = obj.pose.bones.get({json.dumps(bone_name)})
if pose_bone is None:
    raise ValueError(f"Pose bone not found: {bone_name}")

location = {json.dumps(location)}
rotation_euler = {json.dumps(rotation_euler)}
rotation_quaternion = {json.dumps(rotation_quaternion)}
rotation_axis_angle = {json.dumps(rotation_axis_angle)}
scale = {json.dumps(scale)}
rotation_mode = {json.dumps(rotation_mode)}

changed = False
if rotation_mode is not None and pose_bone.rotation_mode != rotation_mode:
    pose_bone.rotation_mode = rotation_mode
    changed = True
if location is not None:
    changed = changed or list(pose_bone.location) != location
    pose_bone.location = location
if rotation_euler is not None:
    if rotation_mode is None:
        pose_bone.rotation_mode = "XYZ"
    changed = changed or list(pose_bone.rotation_euler) != rotation_euler
    pose_bone.rotation_euler = rotation_euler
if rotation_quaternion is not None:
    pose_bone.rotation_mode = "QUATERNION"
    changed = changed or list(pose_bone.rotation_quaternion) != rotation_quaternion
    pose_bone.rotation_quaternion = rotation_quaternion
if rotation_axis_angle is not None:
    pose_bone.rotation_mode = "AXIS_ANGLE"
    changed = changed or list(pose_bone.rotation_axis_angle) != rotation_axis_angle
    pose_bone.rotation_axis_angle = rotation_axis_angle
if scale is not None:
    changed = changed or list(pose_bone.scale) != scale
    pose_bone.scale = scale

result = {{
    "object_name": obj.name,
    "changed": changed,
    "operation": "set_pose_bone_transform",
    "bone_name": pose_bone.name,
    "message": "Pose bone transform updated",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_reset_pose_code(request: RiggingPoseRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-003 pose reset."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    bone_name = validate_bounded_name(request.bone_name, "bone_name") if request.bone_name is not None else None
    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("reset_pose requires an armature object")

bone_name = {json.dumps(bone_name)}
targets = []
if bone_name is not None:
    pb = obj.pose.bones.get(bone_name)
    if pb is None:
        raise ValueError(f"Pose bone not found: {{bone_name}}")
    targets = [pb]
else:
    targets = list(obj.pose.bones)

for pb in targets:
    pb.location = [0.0, 0.0, 0.0]
    pb.rotation_euler = [0.0, 0.0, 0.0]
    pb.rotation_quaternion = [1.0, 0.0, 0.0, 0.0]
    pb.rotation_axis_angle = [0.0, 0.0, 1.0, 0.0]
    pb.scale = [1.0, 1.0, 1.0]

result = {{
    "object_name": obj.name,
    "changed": len(targets) > 0,
    "operation": "reset_pose",
    "bone_name": bone_name,
    "message": "Pose reset to rest state",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_apply_pose_library_code(request: RiggingPoseRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-003 pose library application."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    pose_asset_name = validate_bounded_name(request.pose_asset_name, "pose_asset_name")
    blend_factor = validate_bounded_scalar(request.blend_factor, "blend_factor", 0.0, 1.0)
    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("apply_pose_library requires an armature object")

pose_asset_name = {json.dumps(pose_asset_name)}
blend_factor = {json.dumps(blend_factor)}
action = bpy.data.actions.get(pose_asset_name)
if action is None:
    raise ValueError(f"Pose library action not found: {{pose_asset_name}}")

bpy.context.view_layer.objects.active = obj
bpy.ops.object.mode_set(mode="POSE")
try:
    if hasattr(bpy.ops, "poselib") and hasattr(bpy.ops.poselib, "blend_pose_asset"):
        bpy.ops.poselib.blend_pose_asset(blend_factor=blend_factor, flipped=False)
    else:
        obj.pose_library = action
finally:
    bpy.ops.object.mode_set(mode="OBJECT")

result = {{
    "object_name": obj.name,
    "changed": True,
    "operation": "apply_pose_library",
    "message": f"Applied pose library action: {{pose_asset_name}}",
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_configure_bone_constraint_code(request: RiggingConstraintRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-004 bone constraints."""
    armature_name = validate_bounded_name(request.armature_name, "armature_name")
    bone_name = validate_bounded_name(request.bone_name, "bone_name")
    constraint_type = str(request.constraint_type).strip().upper()
    if constraint_type not in ALLOWED_CONSTRAINT_TYPES:
        raise ValueError(f"Unsupported bone constraint type: {constraint_type}")
    constraint_name = validate_bounded_name(
        request.constraint_name or f"Arwaky_{constraint_type}",
        "constraint_name",
        max_length=MAX_CONSTRAINT_NAME_LENGTH,
    )
    if request.subtarget is not None and len(str(request.subtarget)) > MAX_SUBTARGET_LENGTH:
        raise ValueError(f"subtarget must not exceed {MAX_SUBTARGET_LENGTH} characters")
    if request.pole_subtarget is not None and len(str(request.pole_subtarget)) > MAX_SUBTARGET_LENGTH:
        raise ValueError(f"pole_subtarget must not exceed {MAX_SUBTARGET_LENGTH} characters")
    influence = validate_bounded_scalar(request.influence, "influence", 0.0, 1.0)
    chain_count = int(request.chain_count) if request.chain_count is not None else None
    if chain_count is not None and not 0 <= chain_count <= MAX_IK_CHAIN_COUNT:
        raise ValueError(f"chain_count must be between 0 and {MAX_IK_CHAIN_COUNT}")

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(armature_name)})
if obj is None:
    raise ValueError(f"Armature object not found: {armature_name}")
if obj.type != "ARMATURE":
    raise ValueError("configure_bone_constraint requires an armature object")

pose_bone = obj.pose.bones.get({json.dumps(bone_name)})
if pose_bone is None:
    raise ValueError(f"Pose bone not found: {bone_name}")

constraint_name = {json.dumps(constraint_name)}
constraint_type = {json.dumps(constraint_type)}
enabled = {json.dumps(bool(request.enabled))}
target_object = {json.dumps(request.target_object)}
subtarget = {json.dumps(request.subtarget)}
influence = {json.dumps(influence)}
chain_count = {json.dumps(chain_count)}
pole_target = {json.dumps(request.pole_target)}
pole_subtarget = {json.dumps(request.pole_subtarget)}

constraint = pose_bone.constraints.get(constraint_name)
if enabled:
    if constraint is not None and constraint.type != constraint_type:
        pose_bone.constraints.remove(constraint)
        constraint = None
    if constraint is None:
        constraint = pose_bone.constraints.new(type=constraint_type)
        constraint.name = constraint_name
    target = bpy.data.objects.get(target_object) if target_object else None
    if target_object and target is None:
        raise ValueError(f"Constraint target object not found: {{target_object}}")
    if target is not None:
        constraint.target = target
    if subtarget is not None and hasattr(constraint, "subtarget"):
        constraint.subtarget = subtarget
    if hasattr(constraint, "influence"):
        constraint.influence = influence
    if constraint_type == "IK":
        if chain_count is not None and hasattr(constraint, "chain_count"):
            constraint.chain_count = chain_count
        if pole_target:
            pole_obj = bpy.data.objects.get(pole_target)
            if pole_obj is None:
                raise ValueError(f"IK pole target object not found: {{pole_target}}")
            if hasattr(constraint, "pole_target"):
                constraint.pole_target = pole_obj
        if pole_subtarget is not None and hasattr(constraint, "pole_subtarget"):
            constraint.pole_subtarget = pole_subtarget
    result = {{
        "object_name": obj.name,
        "changed": True,
        "operation": "configure_bone_constraint",
        "bone_name": pose_bone.name,
        "constraint_name": constraint.name,
        "message": "Bone constraint configured",
    }}
else:
    if constraint is not None:
        pose_bone.constraints.remove(constraint)
        changed = True
    else:
        changed = False
    result = {{
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_bone_constraint",
        "bone_name": pose_bone.name,
        "constraint_name": constraint_name,
        "message": "Bone constraint disabled",
    }}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_configure_shape_key_code(request: RiggingShapeKeyRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-005 shape keys."""
    object_name = validate_bounded_name(request.object_name, "object_name")
    shape_key_name = validate_bounded_name(
        request.shape_key_name, "shape_key_name", max_length=MAX_SHAPE_KEY_NAME_LENGTH
    )
    value = validate_bounded_scalar(request.value, "value", -MAX_SHAPE_KEY_SLIDER, MAX_SHAPE_KEY_SLIDER)
    slider_min = validate_bounded_scalar(request.slider_min, "slider_min", -MAX_SHAPE_KEY_SLIDER, MAX_SHAPE_KEY_SLIDER)
    slider_max = validate_bounded_scalar(request.slider_max, "slider_max", -MAX_SHAPE_KEY_SLIDER, MAX_SHAPE_KEY_SLIDER)
    if slider_min > slider_max:
        raise ValueError("slider_min must be less than or equal to slider_max")
    if not slider_min <= value <= slider_max:
        raise ValueError("value must be within slider limits")

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(object_name)})
if obj is None:
    raise ValueError(f"Object not found: {object_name}")
if obj.type != "MESH":
    raise ValueError("configure_shape_key requires a mesh object")

shape_key_name = {json.dumps(shape_key_name)}
enabled = {json.dumps(bool(request.enabled))}
value = {json.dumps(value)}
slider_min = {json.dumps(slider_min)}
slider_max = {json.dumps(slider_max)}

key = obj.data.shape_keys.key_blocks.get(shape_key_name) if obj.data.shape_keys else None
if enabled:
    if key is None:
        key = obj.shape_key_add(name=shape_key_name)
    key.value = value
    key.slider_min = slider_min
    key.slider_max = slider_max
    result = {{
        "object_name": obj.name,
        "changed": True,
        "operation": "configure_shape_key",
        "shape_key_name": key.name,
        "message": "Shape key configured",
    }}
else:
    if key is None:
        raise ValueError(f"Shape key not found: {{shape_key_name}}")
    if key.name == "Basis":
        raise ValueError("Basis shape key cannot be removed")
    obj.shape_key_remove(key)
    result = {{
        "object_name": obj.name,
        "changed": True,
        "operation": "configure_shape_key",
        "shape_key_name": shape_key_name,
        "message": "Shape key removed",
    }}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_get_deformation_state_code(object_name: str) -> PythonCode:
    """Build Blender Python code for FR-Rigging-006 deformation inspection."""
    name = validate_bounded_name(object_name, "object_name")
    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(name)})
if obj is None:
    raise ValueError(f"Object not found: {name}")
if obj.type != "MESH":
    raise ValueError("get_deformation_state requires a mesh object")

armature_modifiers = []
constraints = []
for modifier in list(obj.modifiers)[:{MAX_ARMATURE_MODIFIERS}]:
    if modifier.type == "ARMATURE":
        armature_modifiers.append({{
            "name": modifier.name,
            "object_name": modifier.object.name if modifier.object else None,
        }})
        armature = modifier.object
        if armature and armature.type == "ARMATURE":
            for pose_bone in list(armature.pose.bones)[:{MAX_POSE_BONES_INSPECT}]:
                for constraint in list(pose_bone.constraints)[:{MAX_CONSTRAINTS_PER_BONE}]:
                    constraints.append({{
                        "bone_name": pose_bone.name,
                        "name": constraint.name,
                        "type": constraint.type,
                        "target_object": constraint.target.name if constraint.target else None,
                        "subtarget": getattr(constraint, "subtarget", ""),
                    }})
for constraint in list(obj.constraints)[:{MAX_ARMATURE_MODIFIERS}]:
    constraints.append({{
        "bone_name": None,
        "name": constraint.name,
        "type": constraint.type,
        "target_object": constraint.target.name if constraint.target else None,
        "subtarget": getattr(constraint, "subtarget", ""),
    }})
shape_keys = []
if obj.data.shape_keys:
    for key in list(obj.data.shape_keys.key_blocks)[:{MAX_SHAPE_KEYS_INSPECT}]:
        shape_keys.append({{
            "name": key.name,
            "value": key.value,
            "slider_min": key.slider_min,
            "slider_max": key.slider_max,
        }})
result = {{
    "object_name": obj.name,
    "armature_modifiers": armature_modifiers,
    "constraints": constraints[:{MAX_TOTAL_CONSTRAINTS}],
    "shape_keys": shape_keys,
}}
print(json.dumps(result))
""".strip()
    return PythonCode(code)


def build_bind_armature_modifier_code(request: RiggingDeformationRequestVO) -> PythonCode:
    """Build Blender Python code for FR-Rigging-006 explicit ArmatureModifier binding."""
    object_name = validate_bounded_name(request.object_name, "object_name")
    modifier_name = validate_bounded_name(request.modifier_name or "Armature", "modifier_name")
    armature_name = validate_bounded_name(request.armature_name, "armature_name") if request.enabled else None
    vertex_group = (
        validate_bounded_name(request.vertex_group, "vertex_group") if request.vertex_group is not None else None
    )

    code = f"""
import bpy
import json

obj = bpy.data.objects.get({json.dumps(object_name)})
if obj is None:
    raise ValueError(f"Object not found: {object_name}")
if obj.type != "MESH":
    raise ValueError("bind_armature_modifier requires a mesh object")

modifier_name = {json.dumps(modifier_name)}
enabled = {json.dumps(bool(request.enabled))}
armature_name = {json.dumps(armature_name)}
use_vertex_groups = {json.dumps(bool(request.use_vertex_groups))}
use_bone_envelopes = {json.dumps(bool(request.use_bone_envelopes))}
use_deform_preserve_volume = {json.dumps(bool(request.use_deform_preserve_volume))}
vertex_group = {json.dumps(vertex_group)}
invert_vertex_group = {json.dumps(bool(request.invert_vertex_group))}

mod = obj.modifiers.get(modifier_name)
if enabled:
    arm_obj = bpy.data.objects.get(armature_name)
    if arm_obj is None:
        raise ValueError(f"Armature object not found: {{armature_name}}")
    if arm_obj.type != "ARMATURE":
        raise ValueError(f"Target object is not an armature: {{armature_name}}")
    if mod is not None and mod.type != "ARMATURE":
        obj.modifiers.remove(mod)
        mod = None
    if mod is None:
        mod = obj.modifiers.new(name=modifier_name, type="ARMATURE")
    mod.object = arm_obj
    mod.use_vertex_groups = use_vertex_groups
    mod.use_bone_envelopes = use_bone_envelopes
    mod.use_deform_preserve_volume = use_deform_preserve_volume
    if vertex_group is not None:
        mod.vertex_group = vertex_group
    mod.invert_vertex_group = invert_vertex_group
    result = {{
        "object_name": obj.name,
        "changed": True,
        "operation": "bind_armature_modifier",
        "modifier_name": mod.name,
        "message": "Armature modifier bound",
    }}
else:
    if mod is not None and mod.type == "ARMATURE":
        obj.modifiers.remove(mod)
        changed = True
    else:
        changed = False
    result = {{
        "object_name": obj.name,
        "changed": changed,
        "operation": "bind_armature_modifier",
        "modifier_name": modifier_name,
        "message": "Armature modifier unbound",
    }}
print(json.dumps(result))
""".strip()
    return PythonCode(code)
