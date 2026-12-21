"""Physics orchestrator agent coordinating all 9 physics subsystems.

FR-Physics-001: rigid body dynamics & constraints
FR-Physics-002: cloth simulation & self-collision
FR-Physics-003: soft body simulation
FR-Physics-004: collision deflector surfaces
FR-Physics-005: force fields & wind/vortices
FR-Physics-006: fluid & smoke (mantaflow)
FR-Physics-007: particle systems & boids
FR-Physics-008: dynamic paint canvas & brush
FR-Physics-009: physics baking, cache & timeline sync

Coordinates the 9 subsystem executors under the IPhysicsAggregate facade."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from modules.physics.src.contract_physics_aggregate import IPhysicsAggregate
from modules.physics.src.contract_physics_protocol import (
    IPhysicsCacheProtocol,
    IPhysicsClothProtocol,
    IPhysicsCollisionProtocol,
    IPhysicsDynamicPaintProtocol,
    IPhysicsFluidProtocol,
    IPhysicsForceFieldProtocol,
    IPhysicsParticlesProtocol,
    IPhysicsRigidBodyProtocol,
    IPhysicsSoftBodyProtocol,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCollisionStateVO,
    PhysicsMutationVO,
    PhysicsSoftBodyStateVO,
    PhysicsStateVO,
    SimulationCacheStatusVO,
    SimulationMutationVO,
    SimulationStateVO,
)


class PhysicsOrchestrator(IPhysicsAggregate):
    """Coordinate all 9 physics & simulation subsystems."""

    def __init__(
        self,
        rigid_body: IPhysicsRigidBodyProtocol,
        cloth: IPhysicsClothProtocol,
        soft_body: IPhysicsSoftBodyProtocol,
        collision: IPhysicsCollisionProtocol,
        force_field: IPhysicsForceFieldProtocol,
        fluid: IPhysicsFluidProtocol,
        particles: IPhysicsParticlesProtocol,
        dynamic_paint: IPhysicsDynamicPaintProtocol,
        cache: IPhysicsCacheProtocol,
    ) -> None:
        self._rigid_body = rigid_body
        self._cloth = cloth
        self._soft_body = soft_body
        self._collision = collision
        self._force_field = force_field
        self._fluid = fluid
        self._particles = particles
        self._dynamic_paint = dynamic_paint
        self._cache = cache

    # ─── Block 2: Module Contract ───

    async def get_state(self, object_name: str) -> PhysicsStateVO:
        return await self._rigid_body.get_state(object_name)

    async def get_rigid_body_state(self, object_name: str) -> PhysicsStateVO:
        return await self._rigid_body.get_rigid_body_state(object_name)

    async def configure_rigid_body(
        self,
        object_name: str,
        enabled: bool,
        body_type: str = "ACTIVE",
        mass: float = 1.0,
        kinematic: bool = False,
        collision_shape: str = "CONVEX_HULL",
    ) -> PhysicsMutationVO:
        return await self._rigid_body.configure_rigid_body(
            object_name,
            enabled,
            body_type=body_type,
            mass=mass,
            kinematic=kinematic,
            collision_shape=collision_shape,
        )

    async def configure_rigid_body_constraint(
        self,
        object_name: str,
        target_object: str,
        constraint_type: str = "FIXED",
        enabled: bool = True,
    ) -> PhysicsMutationVO:
        return await self._rigid_body.configure_rigid_body_constraint(
            object_name,
            target_object,
            constraint_type=constraint_type,
            enabled=enabled,
        )

    async def bake_rigid_body_keyframes(
        self,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        return await self._rigid_body.bake_rigid_body_keyframes(
            frame_start=frame_start,
            frame_end=frame_end,
        )

    async def get_cloth_state(self, object_name: str) -> PhysicsStateVO:
        return await self._cloth.get_cloth_state(object_name)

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
    ) -> PhysicsMutationVO:
        return await self._cloth.configure_cloth(
            object_name,
            enabled,
            quality=quality,
            pin_group=pin_group,
            mass=mass,
            tension_stiffness=tension_stiffness,
            bending_stiffness=bending_stiffness,
            damping=damping,
        )

    async def configure_cloth_collision(
        self,
        object_name: str,
        use_collision: bool = True,
        use_self_collision: bool = False,
        distance_min: float = 0.015,
        self_distance_min: float = 0.015,
    ) -> PhysicsMutationVO:
        return await self._cloth.configure_cloth_collision(
            object_name,
            use_collision=use_collision,
            use_self_collision=use_self_collision,
            distance_min=distance_min,
            self_distance_min=self_distance_min,
        )

    async def get_soft_body_state(self, object_name: str) -> PhysicsSoftBodyStateVO:
        return await self._soft_body.get_soft_body_state(object_name)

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
    ) -> PhysicsMutationVO:
        return await self._soft_body.configure_soft_body(
            object_name,
            enabled,
            mass=mass,
            friction=friction,
            speed=speed,
            goal_default=goal_default,
            pull=pull,
            push=push,
            damping=damping,
            step_min=step_min,
            step_max=step_max,
            vertex_group_goal=vertex_group_goal,
        )

    async def get_collision_state(self, object_name: str) -> PhysicsCollisionStateVO:
        return await self._collision.get_collision_state(object_name)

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
    ) -> PhysicsMutationVO:
        return await self._collision.configure_collision(
            object_name,
            enabled,
            damping=damping,
            thickness_outer=thickness_outer,
            thickness_inner=thickness_inner,
            cloth_friction=cloth_friction,
            absorption=absorption,
            use_culling=use_culling,
            use_normal=use_normal,
        )

    async def get_force_field_state(self, object_name: str) -> SimulationStateVO:
        return await self._force_field.get_force_field_state(object_name)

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
    ) -> SimulationMutationVO:
        return await self._force_field.configure_force_field(
            object_name,
            enabled,
            field_type=field_type,
            strength=strength,
            noise=noise,
            flow=flow,
            distance_min=distance_min,
            distance_max=distance_max,
        )

    async def configure_fluid_domain(
        self,
        object_name: str,
        enabled: bool,
        domain_type: str = "LIQUID",
        resolution: int = 64,
        cache_type: str = "REPLAY",
    ) -> SimulationMutationVO:
        return await self._fluid.configure_fluid_domain(
            object_name,
            enabled,
            domain_type=domain_type,
            resolution=resolution,
            cache_type=cache_type,
        )

    async def configure_fluid_flow(
        self,
        object_name: str,
        enabled: bool,
        flow_type: str = "LIQUID",
        flow_behavior: str = "INFLOW",
    ) -> SimulationMutationVO:
        return await self._fluid.configure_fluid_flow(
            object_name,
            enabled,
            flow_type=flow_type,
            flow_behavior=flow_behavior,
        )

    async def configure_fluid_effector(
        self,
        object_name: str,
        enabled: bool,
        effector_type: str = "COLLISION",
    ) -> SimulationMutationVO:
        return await self._fluid.configure_fluid_effector(
            object_name,
            enabled,
            effector_type=effector_type,
        )

    async def bake_fluid(
        self,
        object_name: str,
        bake_target: str = "bake_all",
    ) -> SimulationMutationVO:
        return await self._fluid.bake_fluid(
            object_name,
            bake_target=bake_target,
        )

    async def get_simulation_state(self, object_name: str) -> SimulationStateVO:
        return await self._particles.get_simulation_state(object_name)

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
    ) -> SimulationMutationVO:
        return await self._particles.configure_particle_system(
            object_name,
            enabled,
            count=count,
            frame_start=frame_start,
            frame_end=frame_end,
            lifetime=lifetime,
            physics_type=physics_type,
            particle_type=particle_type,
        )

    async def configure_boid_rules(
        self,
        object_name: str,
        rules: list[str] | tuple[str, ...] = ("GOAL",),
    ) -> SimulationMutationVO:
        return await self._particles.configure_boid_rules(
            object_name,
            rules=rules,
        )

    async def configure_dynamic_paint_canvas(
        self,
        object_name: str,
        enabled: bool,
        surface_type: str = "PAINT",
        surface_format: str = "VERTEX",
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        return await self._dynamic_paint.configure_dynamic_paint_canvas(
            object_name,
            enabled,
            surface_type=surface_type,
            surface_format=surface_format,
            frame_start=frame_start,
            frame_end=frame_end,
        )

    async def configure_dynamic_paint_brush(
        self,
        object_name: str,
        enabled: bool,
        paint_alpha: float = 1.0,
        paint_distance: float = 0.5,
    ) -> PhysicsMutationVO:
        return await self._dynamic_paint.configure_dynamic_paint_brush(
            object_name,
            enabled,
            paint_alpha=paint_alpha,
            paint_distance=paint_distance,
        )

    async def bake_dynamic_paint(
        self,
        object_name: str,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        return await self._dynamic_paint.bake_dynamic_paint(
            object_name,
            frame_start=frame_start,
            frame_end=frame_end,
        )

    async def get_simulation_cache_status(self) -> SimulationCacheStatusVO:
        return await self._cache.get_simulation_cache_status()

    async def bake(
        self,
        frame_start: int | None = None,
        frame_end: int | None = None,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO:
        return await self._cache.bake(
            frame_start=frame_start,
            frame_end=frame_end,
            object_name=object_name,
            modifier_name=modifier_name,
        )

    async def clear_bake(
        self,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO:
        return await self._cache.clear_bake(
            object_name=object_name,
            modifier_name=modifier_name,
        )

    # ─── Block 3: Module Helpers ───
