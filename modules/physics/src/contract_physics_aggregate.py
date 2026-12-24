"""Physics aggregate contract."""

from __future__ import annotations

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
from modules.physics.src.taxonomy_physics_vo import PhysicsMutationVO

__all__ = [
    "IPhysicsAggregate",
    "PhysicsAggregateMutation",
]

PhysicsAggregateMutation = PhysicsMutationVO


class IPhysicsAggregate(
    IPhysicsRigidBodyProtocol,
    IPhysicsClothProtocol,
    IPhysicsSoftBodyProtocol,
    IPhysicsCollisionProtocol,
    IPhysicsForceFieldProtocol,
    IPhysicsFluidProtocol,
    IPhysicsParticlesProtocol,
    IPhysicsDynamicPaintProtocol,
    IPhysicsCacheProtocol,
):
    """Unified physics feature aggregate across all 9 FR subsystems.

    Exposes all 9 FR physics subsystem protocols for agent orchestration.
    Surface layers (CLI, MCP) depend on this facade.
    """

    # ─── Block 1: Module Declaration ───

    # ─── Block 2: Module Contract ───

    # ─── Block 3: Module Helpers ───
