"""Physics DI container and factory."""

from __future__ import annotations

from modules.physics.src.agent_physics_orchestrator import PhysicsOrchestrator
from modules.physics.src.capabilities_physics_cache_executor import PhysicsCacheExecutor
from modules.physics.src.capabilities_physics_cloth_executor import PhysicsClothExecutor
from modules.physics.src.capabilities_physics_collision_executor import PhysicsCollisionExecutor
from modules.physics.src.capabilities_physics_dynamic_paint_executor import (
    PhysicsDynamicPaintExecutor,
)
from modules.physics.src.capabilities_physics_fluid_executor import PhysicsFluidExecutor
from modules.physics.src.capabilities_physics_force_field_executor import PhysicsForceFieldExecutor
from modules.physics.src.capabilities_physics_particles_executor import PhysicsParticlesExecutor
from modules.physics.src.capabilities_physics_rigid_body_executor import PhysicsRigidBodyExecutor
from modules.physics.src.capabilities_physics_soft_body_executor import PhysicsSoftBodyExecutor
from modules.physics.src.contract_physics_aggregate import IPhysicsAggregate
from modules.physics.src.contract_physics_protocol import IGatewayCodeExecutor


class PhysicsContainer:
    """Dependency container wiring all 9 physics subsystem executors into PhysicsOrchestrator."""

    def __init__(self, code_executor: IGatewayCodeExecutor) -> None:
        self._code_executor = code_executor

    def wire(self) -> PhysicsOrchestrator:
        return PhysicsOrchestrator(
            rigid_body=PhysicsRigidBodyExecutor(self._code_executor),
            cloth=PhysicsClothExecutor(self._code_executor),
            soft_body=PhysicsSoftBodyExecutor(self._code_executor),
            collision=PhysicsCollisionExecutor(self._code_executor),
            force_field=PhysicsForceFieldExecutor(self._code_executor),
            fluid=PhysicsFluidExecutor(self._code_executor),
            particles=PhysicsParticlesExecutor(self._code_executor),
            dynamic_paint=PhysicsDynamicPaintExecutor(self._code_executor),
            cache=PhysicsCacheExecutor(self._code_executor),
        )


def create_physics_feature(code_executor: IGatewayCodeExecutor) -> IPhysicsAggregate:
    """Assemble the physics feature aggregate with all 9 subsystem executors."""
    return PhysicsContainer(code_executor).wire()
