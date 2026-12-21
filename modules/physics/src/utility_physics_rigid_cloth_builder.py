"""Physics code builder for Rigid Body, Cloth, Soft Body, Collision, and Force Field."""

from __future__ import annotations

import json

from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCacheRequestVO,
    PhysicsClothRequestVO,
    PhysicsCollisionRequestVO,
    PhysicsForceFieldRequestVO,
    PhysicsRigidBodyRequestVO,
    PhysicsSoftBodyRequestVO,
)

# --- Rigid Body ---


def build_rigid_body_state_code(request: PhysicsRigidBodyRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
rigid = obj.rigid_body
collision_shape = None
if rigid is not None:
    collision_shape = getattr(rigid, "collision_shape", None)
result = {
    "object_name": obj.name,
    "rigid_body_enabled": rigid is not None,
    "rigid_body_type": rigid.type if rigid else None,
    "rigid_body_mass": rigid.mass if rigid else None,
    "rigid_body_kinematic": rigid.kinematic if rigid else None,
    "cloth_enabled": any(m.type == "CLOTH" for m in obj.modifiers),
    "cloth_quality": next((m.settings.quality for m in obj.modifiers if m.type == "CLOTH"), None),
    "cloth_pin_group": next((m.settings.vertex_group_mass for m in obj.modifiers if m.type == "CLOTH"), None),
    "rigid_body_collision_shape": collision_shape,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(request.object_name)))


def build_rigid_body_configure_code(request: PhysicsRigidBodyRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
changed = False
if __ENABLED__:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    if obj.rigid_body is None:
        bpy.ops.rigidbody.object_add()
        changed = True
    rigid = obj.rigid_body
    if rigid.type != __BODY_TYPE__ or rigid.mass != __MASS__ or rigid.kinematic != __KINEMATIC__:
        changed = True
    rigid.type = __BODY_TYPE__
    rigid.mass = __MASS__
    rigid.kinematic = __KINEMATIC__
    if __COLLISION_SHAPE__ is not None:
        rigid.collision_shape = __COLLISION_SHAPE__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_rigid_body",
        "body_type": __BODY_TYPE__ if __ENABLED__ else None,
        "mass": __MASS__ if __ENABLED__ else None,
        "message": "Rigid body configuration updated"
    }
else:
    if obj.rigid_body is not None:
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.rigidbody.object_remove()
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_rigid_body",
        "body_type": None,
        "mass": None,
        "message": "Rigid body disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__BODY_TYPE__", request.body_type),
        ("__MASS__", request.mass),
        ("__KINEMATIC__", request.kinematic),
        ("__COLLISION_SHAPE__", request.collision_shape),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_rigid_body_constraint_code(request: PhysicsRigidBodyRequestVO) -> str:
    code = """
import bpy
target_a = bpy.data.objects.get(__SOURCE_OBJECT__)
target_b = bpy.data.objects.get(__TARGET_OBJECT__)
if target_a is None or target_b is None:
    missing = __SOURCE_OBJECT__ if target_a is None else __TARGET_OBJECT__
    raise ValueError(f"Object not found: {missing}")
if target_a.name == target_b.name:
    raise ValueError("Constraint source and target must be different objects")
changed = False
if __ENABLED__:
    bpy.ops.object.select_all(action="DESELECT")
    target_a.select_set(True)
    bpy.context.view_layer.objects.active = target_a
    if target_a.rigid_body is None:
        bpy.ops.rigidbody.object_add()
        changed = True
    if target_b.rigid_body is None:
        bpy.ops.object.select_all(action="DESELECT")
        target_b.select_set(True)
        bpy.context.view_layer.objects.active = target_b
        bpy.ops.rigidbody.object_add()
        changed = True
    bpy.ops.object.select_all(action="DESELECT")
    target_a.select_set(True)
    bpy.context.view_layer.objects.active = target_a
    if target_a.rigid_body_constraint is None:
        bpy.ops.rigidbody.constraint_add()
        changed = True
    rigid_constraint = target_a.rigid_body_constraint
    if (
        rigid_constraint.type != __CONSTRAINT_TYPE__
        or rigid_constraint.object1 != target_a
        or rigid_constraint.object2 != target_b
        or not rigid_constraint.enabled
    ):
        changed = True
    rigid_constraint.type = __CONSTRAINT_TYPE__
    rigid_constraint.object1 = target_a
    rigid_constraint.object2 = target_b
    rigid_constraint.enabled = True
    result = {
        "object_name": target_a.name,
        "changed": changed,
        "operation": "configure_rigid_body_constraint",
        "body_type": rigid_constraint.type,
        "mass": None,
        "message": "Rigid body constraint configured"
    }
else:
    if target_a.rigid_body_constraint is not None:
        bpy.ops.object.select_all(action="DESELECT")
        target_a.select_set(True)
        bpy.context.view_layer.objects.active = target_a
        bpy.ops.rigidbody.constraint_remove()
        changed = True
    result = {
        "object_name": target_a.name,
        "changed": changed,
        "operation": "configure_rigid_body_constraint",
        "body_type": None,
        "mass": None,
        "message": "Rigid body constraint disabled"
    }
""".strip()
    for token, value in [
        ("__SOURCE_OBJECT__", request.object_name),
        ("__TARGET_OBJECT__", request.target_object or request.object_name),
        ("__CONSTRAINT_TYPE__", request.constraint_type or "FIXED"),
        ("__ENABLED__", request.enabled),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_rigid_body_bake_code(request: PhysicsCacheRequestVO) -> str:
    start = request.frame_start if request.frame_start is not None else 1
    end = request.frame_end if request.frame_end is not None else 250
    code = f"""
import bpy
scene = bpy.context.scene
previous = (scene.frame_start, scene.frame_end)
try:
    scene.frame_start = {start}
    scene.frame_end = {end}
    bpy.ops.ptcache.bake_all(bake=True)
    result = {{
        "object_name": None,
        "changed": True,
        "operation": "bake_rigid_body_keyframes",
        "frame_start": {start},
        "frame_end": {end},
        "message": "Rigid body keyframes baked"
    }}
finally:
    scene.frame_start, scene.frame_end = previous
""".strip()
    return code


# --- Cloth ---


def build_cloth_state_code(request: PhysicsClothRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
cloth = next((m for m in obj.modifiers if m.type == "CLOTH"), None)
settings = cloth.settings if cloth else None
result = {
    "object_name": obj.name,
    "cloth_enabled": cloth is not None,
    "cloth_quality": settings.quality if settings else None,
    "cloth_pin_group": settings.vertex_group_mass if settings else None,
    "cloth_use_collision": settings.use_collision if settings else None,
    "cloth_use_self_collision": settings.use_self_collision if settings else None,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(request.object_name)))


def build_cloth_configure_code(request: PhysicsClothRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
cloth = next((m for m in obj.modifiers if m.type == "CLOTH"), None)
changed = False
if __ENABLED__:
    if cloth is None:
        cloth = obj.modifiers.new(name="Cloth", type="CLOTH")
        changed = True
    if cloth.settings.quality != __QUALITY__:
        changed = True
    cloth.settings.quality = __QUALITY__
    if __PIN_GROUP__ is not None:
        if cloth.settings.vertex_group_mass != __PIN_GROUP__:
            changed = True
        cloth.settings.vertex_group_mass = __PIN_GROUP__
    if __MASS__ is not None:
        if cloth.settings.mass != __MASS__:
            changed = True
        cloth.settings.mass = __MASS__
    if __TENSION_STIFFNESS__ is not None:
        if cloth.settings.tension_stiffness != __TENSION_STIFFNESS__:
            changed = True
        cloth.settings.tension_stiffness = __TENSION_STIFFNESS__
    if __BENDING_STIFFNESS__ is not None:
        if cloth.settings.bending_stiffness != __BENDING_STIFFNESS__:
            changed = True
        cloth.settings.bending_stiffness = __BENDING_STIFFNESS__
    if __DAMPING__ is not None:
        if cloth.settings.tension_damping != __DAMPING__:
            changed = True
        cloth.settings.tension_damping = __DAMPING__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_cloth",
        "quality": cloth.settings.quality,
        "message": "Cloth configuration updated"
    }
else:
    if cloth is not None:
        obj.modifiers.remove(cloth)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_cloth",
        "quality": None,
        "message": "Cloth modifier disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__QUALITY__", request.quality),
        ("__PIN_GROUP__", request.pin_group),
        ("__MASS__", request.mass),
        ("__TENSION_STIFFNESS__", request.tension_stiffness),
        ("__BENDING_STIFFNESS__", request.bending_stiffness),
        ("__DAMPING__", request.damping),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_cloth_collision_code(request: PhysicsClothRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
cloth = next((m for m in obj.modifiers if m.type == "CLOTH"), None)
if cloth is None:
    cloth = obj.modifiers.new(name="Cloth", type="CLOTH")
cloth.settings.collision_settings.use_collision = __USE_COLLISION__
cloth.settings.collision_settings.use_self_collision = __USE_SELF_COLLISION__
cloth.settings.collision_settings.distance_min = __DISTANCE_MIN__
cloth.settings.collision_settings.self_distance_min = __SELF_DISTANCE_MIN__
result = {
    "object_name": obj.name,
    "changed": True,
    "operation": "configure_cloth_collision",
    "quality": None,
    "message": "Cloth collision settings configured"
}
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__USE_COLLISION__", request.use_collision),
        ("__USE_SELF_COLLISION__", request.use_self_collision),
        ("__DISTANCE_MIN__", request.distance_min),
        ("__SELF_DISTANCE_MIN__", request.self_distance_min),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


# --- Soft Body ---


def build_soft_body_state_code(request: PhysicsSoftBodyRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
soft_body = next((m for m in obj.modifiers if m.type == "SOFT_BODY"), None)
settings = soft_body.settings if soft_body else None
result = {
    "object_name": obj.name,
    "soft_body_enabled": soft_body is not None,
    "soft_body_mass": settings.mass if settings else None,
    "soft_body_friction": settings.friction if settings else None,
    "soft_body_goal_default": settings.goal_default if settings else None,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(request.object_name)))


def build_soft_body_configure_code(request: PhysicsSoftBodyRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
if obj.type not in {"MESH", "CURVE", "SURFACE", "LATTICE"}:
    raise ValueError("Soft body requires a mesh, curve, surface, or lattice object")
soft_body = next((m for m in obj.modifiers if m.type == "SOFT_BODY"), None)
changed = False
if __ENABLED__:
    if soft_body is None:
        soft_body = obj.modifiers.new(name="SoftBody", type="SOFT_BODY")
        changed = True
    settings = soft_body.settings
    if (
        settings.mass != __MASS__
        or settings.friction != __FRICTION__
        or settings.speed != __SPEED__
        or settings.goal_default != __GOAL_DEFAULT__
        or settings.pull != __PULL__
        or settings.push != __PUSH__
        or settings.damping != __DAMPING__
        or settings.step_min != __STEP_MIN__
        or settings.step_max != __STEP_MAX__
    ):
        changed = True
    settings.mass = __MASS__
    settings.friction = __FRICTION__
    settings.speed = __SPEED__
    settings.goal_default = __GOAL_DEFAULT__
    settings.pull = __PULL__
    settings.push = __PUSH__
    settings.damping = __DAMPING__
    settings.step_min = __STEP_MIN__
    settings.step_max = __STEP_MAX__
    if __VERTEX_GROUP_GOAL__ is not None:
        settings.vertex_group_goal = __VERTEX_GROUP_GOAL__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_soft_body",
        "mass": settings.mass,
        "message": "Soft body configuration updated"
    }
else:
    if soft_body is not None:
        obj.modifiers.remove(soft_body)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_soft_body",
        "mass": None,
        "message": "Soft body modifier disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__MASS__", request.mass),
        ("__FRICTION__", request.friction),
        ("__SPEED__", request.speed),
        ("__GOAL_DEFAULT__", request.goal_default),
        ("__PULL__", request.pull),
        ("__PUSH__", request.push),
        ("__DAMPING__", request.damping),
        ("__STEP_MIN__", request.step_min),
        ("__STEP_MAX__", request.step_max),
        ("__VERTEX_GROUP_GOAL__", request.vertex_group_goal),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


# --- Collision ---


def build_collision_state_code(request: PhysicsCollisionRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
collision = next((m for m in obj.modifiers if m.type == "COLLISION"), None)
settings = collision.settings if collision else None
result = {
    "object_name": obj.name,
    "collision_enabled": collision is not None,
    "collision_damping": settings.damping if settings else None,
    "collision_thickness_outer": settings.thickness_outer if settings else None,
    "collision_thickness_inner": settings.thickness_inner if settings else None,
    "collision_cloth_friction": settings.cloth_friction if settings else None,
    "collision_absorption": settings.absorption if settings else None,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(request.object_name)))


def build_collision_configure_code(request: PhysicsCollisionRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
if obj.type != "MESH":
    raise ValueError("Collision deflector requires a mesh object")
collision = next((m for m in obj.modifiers if m.type == "COLLISION"), None)
changed = False
if __ENABLED__:
    if collision is None:
        collision = obj.modifiers.new(name="Collision", type="COLLISION")
        changed = True
    settings = collision.settings
    if (
        settings.damping != __DAMPING__
        or settings.thickness_outer != __THICKNESS_OUTER__
        or settings.thickness_inner != __THICKNESS_INNER__
        or settings.cloth_friction != __CLOTH_FRICTION__
        or settings.absorption != __ABSORPTION__
        or settings.use_culling != __USE_CULLING__
        or settings.use_normal != __USE_NORMAL__
    ):
        changed = True
    settings.damping = __DAMPING__
    settings.thickness_outer = __THICKNESS_OUTER__
    settings.thickness_inner = __THICKNESS_INNER__
    settings.cloth_friction = __CLOTH_FRICTION__
    settings.absorption = __ABSORPTION__
    settings.use_culling = __USE_CULLING__
    settings.use_normal = __USE_NORMAL__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_collision",
        "message": "Collision deflector configuration updated"
    }
else:
    if collision is not None:
        obj.modifiers.remove(collision)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_collision",
        "message": "Collision deflector disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__DAMPING__", request.damping),
        ("__THICKNESS_OUTER__", request.thickness_outer),
        ("__THICKNESS_INNER__", request.thickness_inner),
        ("__CLOTH_FRICTION__", request.cloth_friction),
        ("__ABSORPTION__", request.absorption),
        ("__USE_CULLING__", request.use_culling),
        ("__USE_NORMAL__", request.use_normal),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


# --- Force Field ---


def build_force_field_state_code(request: PhysicsForceFieldRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
effector = obj if obj.field is not None else next(
    (item for item in bpy.data.objects if item.get("arwaky_force_target") == obj.name), None
)
field = effector.field if effector is not None else None
result = {
    "object_name": obj.name,
    "force_field_enabled": field is not None and field.type != "NONE",
    "force_field_type": field.type if field is not None and field.type != "NONE" else None,
    "force_field_strength": field.strength if field is not None and field.type != "NONE" else None,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(request.object_name)))


def build_force_field_configure_code(request: PhysicsForceFieldRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError("Object not found: " + __OBJECT_NAME__)
effector = obj if obj.field is not None else next(
    (item for item in bpy.data.objects if item.get("arwaky_force_target") == obj.name), None
)
if __ENABLED__:
    changed = False
    if effector is None or effector.field is None:
        bpy.ops.object.effector_add(type=__FIELD_TYPE__, location=obj.location)
        effector = bpy.context.object
        effector.name = f"{obj.name}_ForceField"
        effector["arwaky_force_target"] = obj.name
        changed = True
    field = effector.field
    previous = (
        field.type,
        field.strength,
        field.noise,
        field.flow,
        field.use_min_distance,
        field.distance_min,
        field.use_max_distance,
        field.distance_max,
    )
    field.type = __FIELD_TYPE__
    field.strength = __STRENGTH__
    field.noise = __NOISE__
    field.flow = __FLOW__
    field.use_min_distance = __DISTANCE_MIN__ > 0
    if __DISTANCE_MIN__ > 0:
        field.distance_min = __DISTANCE_MIN__
    field.use_max_distance = __DISTANCE_MAX__ > 0
    if __DISTANCE_MAX__ > 0:
        field.distance_max = __DISTANCE_MAX__
    current = (
        field.type,
        field.strength,
        field.noise,
        field.flow,
        field.use_min_distance,
        field.distance_min,
        field.use_max_distance,
        field.distance_max,
    )
    changed = changed or previous != current
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_force_field",
        "force_field_type": field.type,
        "message": "Force field configured"
    }
else:
    changed = False
    if effector is not None and effector is not obj and effector.get("arwaky_force_target") == obj.name:
        bpy.data.objects.remove(effector, do_unlink=True)
        changed = True
    elif effector is not None and effector.field is not None and effector.field.type != "NONE":
        effector.field.type = "NONE"
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_force_field",
        "force_field_type": None,
        "message": "Force field disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__FIELD_TYPE__", request.field_type),
        ("__STRENGTH__", request.strength),
        ("__NOISE__", request.noise),
        ("__FLOW__", request.flow),
        ("__DISTANCE_MIN__", request.distance_min),
        ("__DISTANCE_MAX__", request.distance_max),
    ]:
        code = code.replace(token, json.dumps(value))
    return code
