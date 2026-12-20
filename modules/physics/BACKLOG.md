# BACKLOG — physics

## Progress Overview

Progress tracking for the physics module. Entries mirror the nine domain-aligned functional requirements in [FRD.md](FRD.md); status vocabulary is defined in the root [ROADMAP.md](../../ROADMAP.md).

## Backlog Status

### FR-Physics-001: Rigid Body

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Rigid body state inspection (`get_state`) and object toggle (`configure_rigid_body`) exist in `PhysicsExecutor`; constraints, world solver, collision shapes, and keyframe baking pending `IPhysicsRigidBodyProtocol` |
| Risk | `PhysicsOrchestrator` currently injects single `IWaveFeatureProtocol` until subsystem protocols are split |
| Updated | 2026-12-20 |

### FR-Physics-002: Cloth

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Cloth modifier toggle, `quality`, and `pin_group` exist in `PhysicsExecutor`; stiffness, damping, and `ClothCollisionSettings` pending `IPhysicsClothProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Physics-003: Soft Body

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `SoftBodyModifier` or `SoftBodySettings` operations are implemented yet; requires `IPhysicsSoftBodyProtocol` |
| Updated | 2026-12-20 |

### FR-Physics-004: Collision

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `CollisionModifier` or `CollisionSettings` operations are implemented yet; requires `IPhysicsCollisionProtocol` |
| Updated | 2026-12-20 |

### FR-Physics-005: Force Field

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Basic effector creation and strength/noise configuration (`configure_force_field`) exist in `PhysicsExecutor`; remaining effector types, falloff, and `EffectorWeights` pending `IPhysicsForceFieldProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Physics-006: Fluid

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Fluid domain setup (`configure_fluid_domain`) exists in `PhysicsExecutor`; `FluidFlowSettings`, `FluidEffectorSettings`, and `bpy.ops.fluid.*` baking pending `IPhysicsFluidProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Physics-007: Particles

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Basic particle system configuration (`configure_particle_system`) and inspection (`get_simulation_state`) exist in `PhysicsExecutor`; hair and `BoidSettings`/`BoidRule*` pending `IPhysicsParticlesProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

### FR-Physics-008: Dynamic Paint

| Aspect | Detail |
| --- | --- |
| State | Ready |
| Done | None |
| In Progress | None |
| Risk | No `DynamicPaintModifier`, canvas/brush settings, or `bpy.ops.dpaint.*` operations are implemented yet; requires `IPhysicsDynamicPaintProtocol` |
| Updated | 2026-12-20 |

### FR-Physics-009: Cache

| Aspect | Detail |
| --- | --- |
| State | In Progress |
| Done | None |
| In Progress | Scene-wide point cache inspection (`get_simulation_cache_status`), `bake`, and `clear_bake` exist in `PhysicsExecutor`; per-cache targeting pending `IPhysicsCacheProtocol` |
| Risk | None |
| Updated | 2026-12-20 |

## Reference

| Artifact | Purpose | Link |
| --- | --- | --- |
| PRD | Business goals and scope | [PRD.md](../../PRD.md) |
| FRD | Functional requirements specification | [FRD.md](FRD.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
