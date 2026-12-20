"""Physics code builder for Fluid, Particles, Dynamic Paint, and Cache."""

from __future__ import annotations

import json

from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCacheRequestVO,
    PhysicsDynamicPaintRequestVO,
    PhysicsFluidRequestVO,
    PhysicsParticleRequestVO,
)

# --- Fluid ---


def build_fluid_domain_code(request: PhysicsFluidRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Fluid domain requires a mesh object")
modifier = next((m for m in obj.modifiers if m.type == "FLUID"), None)
changed = False
if __ENABLED__:
    if modifier is None:
        modifier = obj.modifiers.new(name="Fluid", type="FLUID")
        changed = True
    modifier.fluid_type = "DOMAIN"
    bpy.context.view_layer.update()
    domain = modifier.domain_settings
    if domain is None:
        raise RuntimeError("Blender did not initialize fluid domain settings")
    if domain.domain_type != __DOMAIN_TYPE__ or domain.resolution_max != __RESOLUTION__ or domain.cache_type != __CACHE_TYPE__:
        changed = True
    domain.domain_type = __DOMAIN_TYPE__
    domain.resolution_max = __RESOLUTION__
    domain.cache_type = __CACHE_TYPE__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_fluid_domain",
        "fluid_domain_type": domain.domain_type,
        "message": "Fluid domain configured"
    }
else:
    if modifier is not None:
        obj.modifiers.remove(modifier)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_fluid_domain",
        "fluid_domain_type": None,
        "message": "Fluid domain disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__DOMAIN_TYPE__", request.domain_type),
        ("__RESOLUTION__", request.resolution),
        ("__CACHE_TYPE__", request.cache_type),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_fluid_flow_code(request: PhysicsFluidRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Fluid flow requires a mesh object")
modifier = next((m for m in obj.modifiers if m.type == "FLUID"), None)
if modifier is None:
    modifier = obj.modifiers.new(name="Fluid", type="FLUID")
    modifier.fluid_type = "FLOW"
bpy.context.view_layer.update()
flow = modifier.flow_settings
if flow is None:
    raise RuntimeError("Blender did not initialize fluid flow settings")
flow.flow_type = __FLOW_TYPE__
flow.flow_behavior = __FLOW_BEHAVIOR__
if __RESOLUTION__ > 0:
    flow.resolution_max = __RESOLUTION__
result = {
    "object_name": obj.name,
    "changed": True,
    "operation": "configure_fluid_flow",
    "fluid_domain_type": __FLOW_TYPE__,
    "message": "Fluid flow configured"
}
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__FLOW_TYPE__", request.flow_type),
        ("__FLOW_BEHAVIOR__", request.flow_behavior),
        ("__RESOLUTION__", request.resolution),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_fluid_effector_code(request: PhysicsFluidRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Fluid effector requires a mesh object")
modifier = next((m for m in obj.modifiers if m.type == "FLUID"), None)
if modifier is None:
    modifier = obj.modifiers.new(name="Fluid", type="FLUID")
    modifier.fluid_type = "EFFECTOR"
bpy.context.view_layer.update()
effector = modifier.effector_settings
if effector is None:
    raise RuntimeError("Blender did not initialize fluid effector settings")
effector.effector_type = __EFFECTOR_TYPE__
result = {
    "object_name": obj.name,
    "changed": True,
    "operation": "configure_fluid_effector",
    "fluid_domain_type": __EFFECTOR_TYPE__,
    "message": "Fluid effector configured"
}
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__EFFECTOR_TYPE__", request.effector_type),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_fluid_bake_code(request: PhysicsFluidRequestVO) -> str:
    bake_target = request.bake_target
    obj_literal = json.dumps(str(request.object_name))
    code = f"""
import bpy
obj = bpy.data.objects.get({obj_literal})
if obj is None:
    raise ValueError(f"Object not found: {{{obj_literal}}}")
modifier = next((m for m in obj.modifiers if m.type == "FLUID"), None)
if modifier is None:
    raise ValueError("Fluid bake requires a fluid modifier")
bpy.context.view_layer.objects.active = obj
getattr(bpy.ops.fluid, {json.dumps(bake_target)})()
result = {{
    "object_name": obj.name,
    "changed": True,
    "operation": "bake_fluid",
    "fluid_domain_type": modifier.fluid_type,
    "message": "Fluid bake completed"
}}
""".strip()
    return code


# --- Particles ---


def build_simulation_state_code(object_name: str) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {__OBJECT_NAME__}")
particles = []
for particle_system in list(obj.particle_systems)[:16]:
    settings = particle_system.settings
    particles.append({
        "name": particle_system.name,
        "count": settings.count,
        "frame_start": settings.frame_start,
        "frame_end": settings.frame_end,
        "lifetime": settings.lifetime,
        "physics_type": settings.physics_type,
    })
effector = obj if obj.field is not None else next(
    (item for item in bpy.data.objects if item.get("arwaky_force_target") == obj.name), None
)
field = effector.field if effector is not None else None
fluid_modifier = next((item for item in obj.modifiers if item.type == "FLUID"), None)
domain = fluid_modifier.domain_settings if fluid_modifier else None
result = {
    "object_name": obj.name,
    "particle_systems": particles,
    "force_field_enabled": field is not None and field.type != "NONE",
    "force_field_type": field.type if field is not None and field.type != "NONE" else None,
    "force_field_strength": field.strength if field is not None and field.type != "NONE" else None,
    "fluid_domain_enabled": domain is not None,
    "fluid_domain_type": domain.domain_type if domain else None,
    "fluid_resolution": domain.resolution_max if domain else None,
    "fluid_cache_type": domain.cache_type if domain else None,
}
""".strip()
    return code.replace("__OBJECT_NAME__", json.dumps(str(object_name)))


def build_particle_configure_code(request: PhysicsParticleRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Particle systems require a mesh object")
changed = False
if __ENABLED__:
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if len(obj.particle_systems) == 0:
        bpy.ops.object.particle_system_add()
        changed = True
    particle_system = obj.particle_systems[-1]
    settings = particle_system.settings
    if (
        settings.count != __COUNT__
        or settings.frame_start != __FRAME_START__
        or settings.frame_end != __FRAME_END__
        or settings.lifetime != __LIFETIME__
        or settings.physics_type != __PHYSICS_TYPE__
    ):
        changed = True
    settings.count = __COUNT__
    settings.frame_start = __FRAME_START__
    settings.frame_end = __FRAME_END__
    settings.lifetime = __LIFETIME__
    settings.physics_type = __PHYSICS_TYPE__
    settings.type = __PARTICLE_TYPE__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_particle_system",
        "particle_system_name": particle_system.name,
        "message": "Particle system configured"
    }
else:
    if len(obj.particle_systems) > 0:
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.particle_system_remove()
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_particle_system",
        "particle_system_name": None,
        "message": "Particle system disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__COUNT__", request.count),
        ("__FRAME_START__", request.frame_start),
        ("__FRAME_END__", request.frame_end),
        ("__LIFETIME__", request.lifetime),
        ("__PHYSICS_TYPE__", request.physics_type),
        ("__PARTICLE_TYPE__", request.particle_type),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_boid_rules_code(request: PhysicsParticleRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
particle_system = next(iter(obj.particle_systems), None)
if particle_system is None:
    raise ValueError("Boid rules require an existing particle system")
settings = particle_system.settings
if settings.physics_type != "BOIDS":
    raise ValueError("Boid rules require physics_type BOIDS")
boid_settings = settings.boid_settings
if boid_settings is None:
    raise ValueError("Boid settings are not available")
rules = __BOID_RULES__
for rule_type in rules:
    boid_settings.enable_rule = True
    rule = getattr(boid_settings, "boid_rule_" + rule_type.lower(), None)
    if rule is not None:
        rule.enabled = True
result = {
    "object_name": obj.name,
    "changed": True,
    "operation": "configure_boid_rules",
    "particle_system_name": particle_system.name,
    "message": "Boid rules configured"
}
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__BOID_RULES__", list(request.boid_rules)),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


# --- Dynamic Paint ---


def build_dynamic_paint_canvas_code(request: PhysicsDynamicPaintRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Dynamic paint canvas requires a mesh object")
paint = next((m for m in obj.modifiers if m.type == "DYNAMIC_PAINT"), None)
changed = False
if __ENABLED__:
    if paint is None:
        paint = obj.modifiers.new(name="DynamicPaint", type="DYNAMIC_PAINT")
        changed = True
    settings = paint.settings
    settings.role = "CANVAS"
    settings.surface_type = __SURFACE_TYPE__
    settings.paint_alpha = __PAINT_ALPHA__
    settings.paint_distance = __PAINT_DISTANCE__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_dynamic_paint_canvas",
        "message": "Dynamic paint canvas configured"
    }
else:
    if paint is not None:
        obj.modifiers.remove(paint)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_dynamic_paint_canvas",
        "message": "Dynamic paint canvas disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__SURFACE_TYPE__", request.surface_type),
        ("__PAINT_ALPHA__", request.paint_alpha),
        ("__PAINT_DISTANCE__", request.paint_distance),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_dynamic_paint_brush_code(request: PhysicsDynamicPaintRequestVO) -> str:
    code = """
import bpy
obj = bpy.data.objects.get(__OBJECT_NAME__)
if obj is None:
    raise ValueError(f"Object not found: {obj.name}")
if obj.type != "MESH":
    raise ValueError("Dynamic paint brush requires a mesh object")
paint = next((m for m in obj.modifiers if m.type == "DYNAMIC_PAINT"), None)
changed = False
if __ENABLED__:
    if paint is None:
        paint = obj.modifiers.new(name="DynamicPaint", type="DYNAMIC_PAINT")
        changed = True
    settings = paint.settings
    settings.role = "BRUSH"
    settings.paint_alpha = __PAINT_ALPHA__
    settings.paint_distance = __PAINT_DISTANCE__
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_dynamic_paint_brush",
        "message": "Dynamic paint brush configured"
    }
else:
    if paint is not None:
        obj.modifiers.remove(paint)
        changed = True
    result = {
        "object_name": obj.name,
        "changed": changed,
        "operation": "configure_dynamic_paint_brush",
        "message": "Dynamic paint brush disabled"
    }
""".strip()
    for token, value in [
        ("__OBJECT_NAME__", request.object_name),
        ("__ENABLED__", request.enabled),
        ("__PAINT_ALPHA__", request.paint_alpha),
        ("__PAINT_DISTANCE__", request.paint_distance),
    ]:
        code = code.replace(token, json.dumps(value))
    return code


def build_dynamic_paint_bake_code(request: PhysicsDynamicPaintRequestVO) -> str:
    start = request.frame_start if request.frame_start is not None else 1
    end = request.frame_end if request.frame_end is not None else 250
    obj_literal = json.dumps(str(request.object_name))
    code = f"""
import bpy
obj = bpy.data.objects.get({obj_literal})
if obj is None:
    raise ValueError(f"Object not found: {{{obj_literal}}}")
paint = next((m for m in obj.modifiers if m.type == "DYNAMIC_PAINT"), None)
if paint is None:
    raise ValueError("Dynamic paint bake requires a canvas modifier")
if paint.settings.role != "CANVAS":
    raise ValueError("Dynamic paint bake requires a canvas role")
bpy.context.view_layer.objects.active = obj
bpy.ops.dpaint.bake(bake=True, frame_start={start}, frame_end={end})
result = {{
    "object_name": obj.name,
    "changed": True,
    "operation": "bake_dynamic_paint",
    "message": "Dynamic paint bake completed"
}}
""".strip()
    return code


# --- Cache ---


def build_cache_status_code() -> str:
    code = """
import bpy
scene = bpy.context.scene
caches = []
for obj in list(bpy.data.objects)[:1000]:
    for modifier in list(obj.modifiers)[:32]:
        if modifier.type not in {"CLOTH", "FLUID", "SOFT_BODY", "DYNAMIC_PAINT"}:
            continue
        point_cache = getattr(modifier, "point_cache", None)
        domain = getattr(modifier, "domain_settings", None)
        caches.append({
            "object_name": obj.name,
            "modifier_name": modifier.name,
            "modifier_type": modifier.type,
            "is_baked": bool(getattr(point_cache, "is_baked", False)) if point_cache else False,
            "cache_frame_start": getattr(domain, "cache_frame_start", None)
            if domain
            else getattr(point_cache, "frame_start", None),
            "cache_frame_end": getattr(domain, "cache_frame_end", None)
            if domain
            else getattr(point_cache, "frame_end", None),
        })
result = {
    "frame_start": scene.frame_start,
    "frame_end": scene.frame_end,
    "current_frame": scene.frame_current,
    "cache_states": caches[:100],
}
""".strip()
    return code


def build_cache_bake_code(request: PhysicsCacheRequestVO) -> str:
    start = request.frame_start if request.frame_start is not None else 1
    end = request.frame_end if request.frame_end is not None else 250
    target_object = request.object_name
    target_modifier = request.modifier_name
    if target_object and target_modifier:
        target_clause = f"""
target_obj = bpy.data.objects.get({json.dumps(target_object)})
if target_obj is None:
    raise ValueError("Target object not found")
target_mod = next((m for m in target_obj.modifiers if m.name == {json.dumps(target_modifier)}), None)
if target_mod is None:
    raise ValueError("Target modifier not found")
"""
    else:
        target_clause = "target_obj = None\ntarget_mod = None"
    code = f"""
import bpy
scene = bpy.context.scene
previous = (scene.frame_start, scene.frame_end)
try:
    scene.frame_start = {start}
    scene.frame_end = {end}
    {target_clause}
    if target_obj is not None:
        bpy.ops.ptcache.bake(target_mod.point_cache, bake=True)
    else:
        bpy.ops.ptcache.bake_all(bake=True)
    result = {{
        "object_name": None,
        "changed": True,
        "operation": "bake_physics_simulation",
        "frame_start": {start},
        "frame_end": {end},
        "message": "Physics bake completed"
    }}
finally:
    scene.frame_start, scene.frame_end = previous
""".strip()
    return code


def build_cache_clear_code() -> str:
    code = """
import bpy
bpy.ops.ptcache.free_bake_all()
result = {
    "object_name": None,
    "changed": True,
    "operation": "clear_physics_bake",
    "message": "Physics bake cleared"
}
""".strip()
    return code
