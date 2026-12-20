"""Physics domain events for all 9 FR subsystems."""

from __future__ import annotations

from dataclasses import dataclass

from modules.physics.src.taxonomy_physics_vo import PhysicsMutationVO


@dataclass(frozen=True)
class PhysicsRigidBodyConfiguredEvent:
    event_name: str = "physics.rigid_body.configured"
    mutation: PhysicsMutationVO | None = None


@dataclass(frozen=True)
class PhysicsClothConfiguredEvent:
    event_name: str = "physics.cloth.configured"
    mutation: PhysicsMutationVO | None = None


@dataclass(frozen=True)
class PhysicsSoftBodyConfiguredEvent:
    event_name: str = "physics.soft_body.configured"
    mutation: PhysicsMutationVO | None = None


@dataclass(frozen=True)
class PhysicsCollisionConfiguredEvent:
    event_name: str = "physics.collision.configured"
    mutation: PhysicsMutationVO | None = None


@dataclass(frozen=True)
class PhysicsForceFieldConfiguredEvent:
    event_name: str = "physics.force_field.configured"
    object_name: str | None = None
    field_type: str | None = None


@dataclass(frozen=True)
class PhysicsFluidConfiguredEvent:
    event_name: str = "physics.fluid.configured"
    object_name: str | None = None
    role: str | None = None


@dataclass(frozen=True)
class PhysicsParticlesConfiguredEvent:
    event_name: str = "physics.particles.configured"
    object_name: str | None = None
    physics_type: str | None = None


@dataclass(frozen=True)
class PhysicsDynamicPaintConfiguredEvent:
    event_name: str = "physics.dynamic_paint.configured"
    mutation: PhysicsMutationVO | None = None


@dataclass(frozen=True)
class PhysicsCacheUpdatedEvent:
    event_name: str = "physics.cache.updated"
    mutation: PhysicsMutationVO | None = None
