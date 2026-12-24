"""Physics value objects shared across AES layers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PhysicsStateVO:
    object_name: str
    rigid_body_enabled: bool
    rigid_body_type: str | None
    rigid_body_mass: float | None
    rigid_body_kinematic: bool | None
    cloth_enabled: bool
    cloth_quality: int | None
    cloth_pin_group: str | None
    rigid_body_collision_shape: str | None = None
    cloth_use_collision: bool | None = None
    cloth_use_self_collision: bool | None = None


@dataclass(frozen=True)
class PhysicsMutationVO:
    object_name: str | None
    changed: bool
    operation: str
    body_type: str | None = None
    mass: float | None = None
    quality: int | None = None
    frame_start: int | None = None
    frame_end: int | None = None
    message: str = ""
    details: dict[str, object] | None = None


@dataclass(frozen=True)
class SimulationStateVO:
    object_name: str
    particle_system_count: int
    particle_systems: tuple[dict[str, object], ...]
    force_field_enabled: bool
    force_field_type: str | None
    force_field_strength: float | None
    fluid_domain_enabled: bool
    fluid_domain_type: str | None
    fluid_resolution: int | None
    fluid_cache_type: str | None


@dataclass(frozen=True)
class SimulationCacheStatusVO:
    frame_start: int
    frame_end: int
    current_frame: int
    cache_states: tuple[dict[str, object], ...]


@dataclass(frozen=True)
class SimulationMutationVO:
    object_name: str | None
    changed: bool
    operation: str
    particle_system_name: str | None = None
    force_field_type: str | None = None
    fluid_domain_type: str | None = None
    message: str = ""
    details: dict[str, object] | None = None


@dataclass(frozen=True)
class PhysicsSoftBodyStateVO:
    object_name: str
    soft_body_enabled: bool
    soft_body_mass: float | None = None
    soft_body_friction: float | None = None
    soft_body_goal_default: float | None = None


@dataclass(frozen=True)
class PhysicsCollisionStateVO:
    object_name: str
    collision_enabled: bool
    collision_damping: float | None = None
    collision_thickness_outer: float | None = None
    collision_thickness_inner: float | None = None
    collision_cloth_friction: float | None = None
    collision_absorption: float | None = None


@dataclass(frozen=True)
class PhysicsRigidBodyRequestVO:
    object_name: str
    enabled: bool = True
    body_type: str = "ACTIVE"
    mass: float = 1.0
    kinematic: bool = False
    collision_shape: str = "CONVEX_HULL"
    constraint_type: str | None = None
    target_object: str | None = None


@dataclass(frozen=True)
class PhysicsClothRequestVO:
    object_name: str
    enabled: bool = True
    quality: int = 5
    pin_group: str | None = None
    mass: float | None = None
    tension_stiffness: float | None = None
    bending_stiffness: float | None = None
    damping: float | None = None
    use_collision: bool = True
    use_self_collision: bool = False
    distance_min: float = 0.015
    self_distance_min: float = 0.015


@dataclass(frozen=True)
class PhysicsSoftBodyRequestVO:
    object_name: str
    enabled: bool = True
    mass: float = 1.0
    friction: float = 0.5
    speed: float = 1.0
    goal_default: float = 0.7
    pull: float = 0.5
    push: float = 0.5
    damping: float = 0.0
    step_min: int = 10
    step_max: int = 300
    vertex_group_goal: str | None = None


@dataclass(frozen=True)
class PhysicsCollisionRequestVO:
    object_name: str
    enabled: bool = True
    damping: float = 0.1
    thickness_outer: float = 0.02
    thickness_inner: float = 0.2
    cloth_friction: float = 5.0
    absorption: float = 0.0
    use_culling: bool = True
    use_normal: bool = False


@dataclass(frozen=True)
class PhysicsForceFieldRequestVO:
    object_name: str
    enabled: bool = True
    field_type: str = "FORCE"
    strength: float = 1.0
    noise: float = 0.0
    flow: float = 0.0
    distance_min: float = 0.0
    distance_max: float = 0.0


@dataclass(frozen=True)
class PhysicsFluidRequestVO:
    object_name: str
    enabled: bool = True
    role: str = "DOMAIN"
    domain_type: str = "LIQUID"
    resolution: int = 64
    cache_type: str = "REPLAY"
    flow_type: str = "LIQUID"
    flow_behavior: str = "INFLOW"
    effector_type: str = "COLLISION"
    bake_target: str = "bake_all"


@dataclass(frozen=True)
class PhysicsParticleRequestVO:
    object_name: str
    enabled: bool = True
    particle_type: str = "EMITTER"
    count: int = 1000
    frame_start: int = 1
    frame_end: int = 200
    lifetime: float = 50.0
    physics_type: str = "NEWTON"
    boid_rules: tuple[str, ...] = ()


@dataclass(frozen=True)
class PhysicsDynamicPaintRequestVO:
    object_name: str
    enabled: bool = True
    role: str = "CANVAS"
    surface_type: str = "PAINT"
    surface_format: str = "VERTEX"
    paint_alpha: float = 1.0
    paint_distance: float = 0.5
    frame_start: int = 1
    frame_end: int = 250


@dataclass(frozen=True)
class PhysicsCacheRequestVO:
    frame_start: int | None = None
    frame_end: int | None = None
    object_name: str | None = None
    modifier_name: str | None = None
