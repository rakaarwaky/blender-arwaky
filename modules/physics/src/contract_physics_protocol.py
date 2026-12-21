"""Physics capability protocols for all 9 FR subsystems."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCollisionStateVO,
    PhysicsMutationVO,
    PhysicsSoftBodyStateVO,
    PhysicsStateVO,
    SimulationCacheStatusVO,
    SimulationMutationVO,
    SimulationStateVO,
)


@runtime_checkable
class IGatewayCodeExecutor(Protocol):
    """Protocol for Blender code execution gateways."""

    async def execute_blender_code(self, code: str) -> object: ...


class IPhysicsRigidBodyProtocol(ABC):
    """FR-Physics-001: Rigid Body Dynamics & Constraints."""

    @abstractmethod
    async def get_state(self, object_name: str) -> PhysicsStateVO:
        """Backward-compatible alias for get_rigid_body_state(object_name)."""
        ...

    @abstractmethod
    async def get_rigid_body_state(self, object_name: str) -> PhysicsStateVO: ...

    @abstractmethod
    async def configure_rigid_body(
        self,
        object_name: str,
        enabled: bool,
        body_type: str = "ACTIVE",
        mass: float = 1.0,
        kinematic: bool = False,
        collision_shape: str = "CONVEX_HULL",
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def configure_rigid_body_constraint(
        self,
        object_name: str,
        target_object: str,
        constraint_type: str = "FIXED",
        enabled: bool = True,
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def bake_rigid_body_keyframes(
        self,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO: ...


class IPhysicsClothProtocol(ABC):
    """FR-Physics-002: Cloth Simulation & Self-Collision."""

    @abstractmethod
    async def get_cloth_state(self, object_name: str) -> PhysicsStateVO: ...

    @abstractmethod
    async def configure_cloth(
        self,
        object_name: str,
        enabled: bool,
        quality: int = 5,
        pin_group: str | None = None,
        mass: float | None = None,
        tension_stiffness: float | None = None,
        bending_stiffness: float | None = None,
        damping: float | None = None,
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def configure_cloth_collision(
        self,
        object_name: str,
        use_collision: bool = True,
        use_self_collision: bool = False,
        distance_min: float = 0.015,
        self_distance_min: float = 0.015,
    ) -> PhysicsMutationVO: ...


class IPhysicsSoftBodyProtocol(ABC):
    """FR-Physics-003: Soft Body Simulation."""

    @abstractmethod
    async def get_soft_body_state(self, object_name: str) -> PhysicsSoftBodyStateVO: ...

    @abstractmethod
    async def configure_soft_body(
        self,
        object_name: str,
        enabled: bool,
        mass: float = 1.0,
        friction: float = 0.5,
        speed: float = 1.0,
        goal_default: float = 0.7,
        pull: float = 0.5,
        push: float = 0.5,
        damping: float = 0.0,
        step_min: int = 10,
        step_max: int = 300,
        vertex_group_goal: str | None = None,
    ) -> PhysicsMutationVO: ...


class IPhysicsCollisionProtocol(ABC):
    """FR-Physics-004: Collision & Deflector Surfaces."""

    @abstractmethod
    async def get_collision_state(self, object_name: str) -> PhysicsCollisionStateVO: ...

    @abstractmethod
    async def configure_collision(
        self,
        object_name: str,
        enabled: bool,
        damping: float = 0.1,
        thickness_outer: float = 0.02,
        thickness_inner: float = 0.2,
        cloth_friction: float = 5.0,
        absorption: float = 0.0,
        use_culling: bool = True,
        use_normal: bool = False,
    ) -> PhysicsMutationVO: ...


class IPhysicsForceFieldProtocol(ABC):
    """FR-Physics-005: Force Fields & Wind/Vortex."""

    @abstractmethod
    async def get_force_field_state(self, object_name: str) -> SimulationStateVO: ...

    @abstractmethod
    async def configure_force_field(
        self,
        object_name: str,
        enabled: bool,
        field_type: str = "FORCE",
        strength: float = 1.0,
        noise: float = 0.0,
        flow: float = 0.0,
        distance_min: float = 0.0,
        distance_max: float = 0.0,
    ) -> SimulationMutationVO: ...


class IPhysicsFluidProtocol(ABC):
    """FR-Physics-006: Fluid & Smoke Simulation (Mantaflow)."""

    @abstractmethod
    async def configure_fluid_domain(
        self,
        object_name: str,
        enabled: bool,
        domain_type: str = "LIQUID",
        resolution: int = 64,
        cache_type: str = "REPLAY",
    ) -> SimulationMutationVO: ...

    @abstractmethod
    async def configure_fluid_flow(
        self,
        object_name: str,
        enabled: bool,
        flow_type: str = "LIQUID",
        flow_behavior: str = "INFLOW",
    ) -> SimulationMutationVO: ...

    @abstractmethod
    async def configure_fluid_effector(
        self,
        object_name: str,
        enabled: bool,
        effector_type: str = "COLLISION",
    ) -> SimulationMutationVO: ...

    @abstractmethod
    async def bake_fluid(
        self,
        object_name: str,
        bake_target: str = "bake_all",
    ) -> SimulationMutationVO: ...


class IPhysicsParticlesProtocol(ABC):
    """FR-Physics-007: Particle Systems & Boids."""

    @abstractmethod
    async def get_simulation_state(self, object_name: str) -> SimulationStateVO: ...

    @abstractmethod
    async def configure_particle_system(
        self,
        object_name: str,
        enabled: bool,
        count: int = 1000,
        frame_start: int = 1,
        frame_end: int = 200,
        lifetime: float = 50.0,
        physics_type: str = "NEWTON",
        particle_type: str = "EMITTER",
    ) -> SimulationMutationVO: ...

    @abstractmethod
    async def configure_boid_rules(
        self,
        object_name: str,
        rules: list[str] | tuple[str, ...] = ("GOAL",),
    ) -> SimulationMutationVO: ...


class IPhysicsDynamicPaintProtocol(ABC):
    """FR-Physics-008: Dynamic Paint Canvas & Brush."""

    @abstractmethod
    async def configure_dynamic_paint_canvas(
        self,
        object_name: str,
        enabled: bool,
        surface_type: str = "PAINT",
        surface_format: str = "VERTEX",
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def configure_dynamic_paint_brush(
        self,
        object_name: str,
        enabled: bool,
        paint_alpha: float = 1.0,
        paint_distance: float = 0.5,
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def bake_dynamic_paint(
        self,
        object_name: str,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO: ...


class IPhysicsCacheProtocol(ABC):
    """FR-Physics-009: Physics Baking, Cache & Timeline Sync."""

    @abstractmethod
    async def get_simulation_cache_status(self) -> SimulationCacheStatusVO: ...

    @abstractmethod
    async def bake(
        self,
        frame_start: int | None = None,
        frame_end: int | None = None,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO: ...

    @abstractmethod
    async def clear_bake(
        self,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO: ...
