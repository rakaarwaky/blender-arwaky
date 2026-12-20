# FRD — Physics

## Feature Overview

The Physics feature sits in the Blender simulation domain, invoked by the Dispatcher and MCP/CLI surfaces through `PhysicsOrchestrator` and delegating Blender execution to the Gateway while coordinating long-running bakes with the Job subsystem. It provides bounded, structured rigid body, cloth, soft body, collision, force field, fluid, particle, dynamic paint, and simulation cache operations across nine capability subsystems without exposing arbitrary Blender Python execution.

## Functional Requirements

### FR-Physics-001: Rigid Body

**Description:** Configure and inspect rigid body world settings, active/passive rigid body objects, mass calculation, collision shapes, constraints, and keyframe baking (`RigidBodyWorld`, `RigidBodyObject`, `RigidBodyConstraint`, `bpy.ops.rigidbody.*`).

#### Business Logic
- Validate rigid body type (`ACTIVE`, `PASSIVE`), collision shape (`BOX`, `SPHERE`, `CAPSULE`, `CYLINDER`, `CONE`, `CONVEX_HULL`, `MESH`), and finite mass (`0.001..1000000`) before mutating `obj.rigid_body`.
- Support creating and configuring `RigidBodyConstraint` links (`FIXED`, `POINT`, `HINGE`, `SLIDER`, `PISTON`, `GENERIC`, `GENERIC_SPRING`, `MOTOR`) between two validated objects.
- Support `RigidBodyWorld` step/solver configuration and baking rigid body simulation to object keyframes within bounded frame ranges.

#### Edge Cases
- Target object does not exist in `bpy.data.objects`: raise `ValueError` naming the missing object.
- Mass is outside `0.001..1000000` or non-finite: reject with `ValueError`.
- Constraint references identical source and target object or missing object: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsRigidBodyRequestVO` (object name, enabled flag, body type, mass, kinematic flag, collision shape, constraint type/targets) |
| **Output** | `PhysicsStateVO` or `PhysicsMutationVO` reflecting updated rigid body or constraint state |
| **Protocol** | `IPhysicsRigidBodyProtocol` |
| **Method** | `get_rigid_body_state`, `configure_rigid_body`, `configure_rigid_body_constraint`, `bake_rigid_body_keyframes` |
| **Event** | `physics.rigid_body.configured` |
| **Error** | `ValueError` for missing object, invalid body/constraint type, or out-of-range mass; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with no rigid body | Caller invokes `configure_rigid_body` with `type="ACTIVE"`, `mass=2.5` | `obj.rigid_body` is created with mass `2.5` and `changed=True` |
| Two mesh objects in scene | Caller invokes `configure_rigid_body_constraint` with `type="HINGE"` | Constraint object is created linking both targets and `changed=True` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Rigid body configuration latency | <= 200ms |
| Out-of-range mass/shape rejection rate | 100% |

### FR-Physics-002: Cloth

**Description:** Configure and inspect cloth simulation modifiers, solver quality, stiffness/damping properties, vertex pinning groups, and cloth self/object collision settings (`ClothModifier`, `ClothSettings`, `ClothCollisionSettings`).

#### Business Logic
- Validate mesh object existence and enforce bounded `quality` (`1..80`), `mass` (`0.001..100.0`), and finite stiffness/damping parameters before mutating `ClothSettings`.
- Validate optional `vertex_group_mass` (pin group) length (`<= 64` chars) and existence on the target mesh when specified.
- Configure `ClothCollisionSettings` (`use_collision`, `use_self_collision`, `distance_min`, `self_distance_min`) with positive bounded distances.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `quality` is outside `1..80` or `distance_min` is negative: reject with `ValueError`.
- Referenced `pin_group` vertex group does not exist on the mesh: emit a validation error before mutating the modifier.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsClothRequestVO` (object name, enabled flag, quality, pin group, stiffness/damping values, collision settings) |
| **Output** | `PhysicsStateVO` or `PhysicsMutationVO` with applied cloth configuration |
| **Protocol** | `IPhysicsClothProtocol` |
| **Method** | `get_cloth_state`, `configure_cloth`, `configure_cloth_collision` |
| **Event** | `physics.cloth.configured` |
| **Error** | `ValueError` for non-mesh object, out-of-range quality, or missing pin group; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with no cloth modifier | Caller invokes `configure_cloth` with `quality=10` | `CLOTH` modifier is added with quality `10` and `changed=True` |
| Mesh object | Caller invokes `configure_cloth` with `quality=200` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cloth configuration latency | <= 200ms |
| Out-of-bounds quality/distance rejection rate | 100% |

### FR-Physics-003: Soft Body

**Description:** Configure and inspect deformable soft body simulation modifiers, goal weights, edge springs, and solver step bounds (`SoftBodyModifier`, `SoftBodySettings`).

#### Business Logic
- Validate target mesh or curve object and add/remove `SOFT_BODY` modifier idempotently.
- Enforce bounded solver parameters (`mass`, `friction`, `speed`, `goal_default`, `pull`, `push`, `damping`, `step_min`, `step_max`) to prevent solver instability.
- Validate optional `vertex_group_goal` against the object's vertex groups when provided.

#### Edge Cases
- Target object type does not support `SOFT_BODY` modifier: raise `ValueError`.
- `step_min > step_max` or non-finite spring stiffness supplied: reject with `ValueError`.
- Disabling soft body when none is attached: return `PhysicsMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsSoftBodyRequestVO` (object name, enabled flag, mass, friction, goal/edge spring parameters, solver steps) |
| **Output** | `PhysicsMutationVO` reflecting created, updated, or removed soft body modifier |
| **Protocol** | `IPhysicsSoftBodyProtocol` |
| **Method** | `get_soft_body_state`, `configure_soft_body` |
| **Event** | `physics.soft_body.configured` |
| **Error** | `ValueError` for unsupported object type, invalid step bounds, or non-finite stiffness; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh object with no soft body modifier | Caller invokes `configure_soft_body` with `enabled=True` and `mass=1.0` | `SOFT_BODY` modifier is created and `changed=True` |
| Mesh object | Caller sets `step_min=20` and `step_max=5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Soft body configuration latency | <= 200ms |
| Solver step bounds validation accuracy | 100% |

### FR-Physics-004: Collision

**Description:** Configure and inspect surface collision deflectors for cloth, soft body, and particle interactions (`CollisionModifier`, `CollisionSettings`).

#### Business Logic
- Validate target mesh object and attach or remove `COLLISION` modifier idempotently.
- Enforce bounded `CollisionSettings` parameters (`damping` in `[0, 1]`, `thickness_outer` and `thickness_inner` in `[0.001, 1.0]`, `cloth_friction` in `[0, 80]`, `absorption` in `[0, 1]`).
- Support toggling `use_culling` and `use_normal` for one-sided vs two-sided collision surfaces.

#### Edge Cases
- Non-mesh object passed to collision configuration: reject with `ValueError`.
- `damping` or `absorption` outside `[0, 1]`: reject with `ValueError`.
- `thickness_outer` is zero or negative: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsCollisionRequestVO` (object name, enabled flag, damping, outer/inner thickness, cloth friction, absorption, culling flags) |
| **Output** | `PhysicsMutationVO` reflecting applied collision deflector settings |
| **Protocol** | `IPhysicsCollisionProtocol` |
| **Method** | `get_collision_state`, `configure_collision` |
| **Event** | `physics.collision.configured` |
| **Error** | `ValueError` for non-mesh object or out-of-range damping/thickness; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh floor object | Caller invokes `configure_collision` with `damping=0.5`, `thickness_outer=0.02` | `COLLISION` modifier is attached with validated settings and `changed=True` |
| Mesh object | Caller sets `damping=1.5` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Collision configuration latency | <= 200ms |
| Out-of-range damping/thickness rejection rate | 100% |

### FR-Physics-005: Force Field

**Description:** Create, configure, and remove physics force field effectors and effector weights (`FieldSettings`, `EffectorWeights`, `bpy.ops.object.effector_add`).

#### Business Logic
- Validate force field type (`FORCE`, `WIND`, `VORTEX`, `MAGNET`, `TURBULENCE`, `DRAG`, `HARMONIC`, `CHARGE`, `LENNARDJ`, `TEXTURE`, `GUIDE`, `BOID`, `FLUID_FLOW`) against the allowed effector set.
- Enforce finite, bounded `strength` (`-1e6..1e6`), `noise` (`0..1e6`), `flow`, and falloff distance parameters on `FieldSettings`.
- Support disabling or unlinking owned force-field effector empties cleanly without leaving orphan objects.

#### Edge Cases
- Target object does not exist: raise `ValueError`.
- Unsupported `field_type` or non-finite `strength`/`noise`: reject with `ValueError`.
- Disabling force field on an object with no effector attached: return `SimulationMutationVO(changed=False)` idempotently.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsForceFieldRequestVO` (object name, enabled flag, field type, strength, noise, flow, falloff settings) |
| **Output** | `SimulationStateVO` or `SimulationMutationVO` with resolved effector state |
| **Protocol** | `IPhysicsForceFieldProtocol` |
| **Method** | `get_force_field_state`, `configure_force_field` |
| **Event** | `physics.force_field.configured` |
| **Error** | `ValueError` for missing object, unsupported field type, or out-of-range strength/noise; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene object without force field | Caller invokes `configure_force_field` with `type="WIND"`, `strength=5.0` | Wind effector is created/configured and `changed=True` |
| Scene object | Caller passes `noise=-1.0` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Force field configuration latency | <= 200ms |
| Non-finite strength/noise rejection rate | 100% |

### FR-Physics-006: Fluid

**Description:** Configure and bake Mantaflow fluid domains, emitters/flows, and effectors (`FluidModifier`, `FluidDomainSettings`, `FluidFlowSettings`, `FluidEffectorSettings`, `bpy.ops.fluid.*`).

#### Business Logic
- Validate fluid role (`DOMAIN`, `FLOW`, `EFFECTOR`), domain type (`LIQUID`, `GAS`), resolution (`4..512`), and cache type (`REPLAY`, `MODULAR`, `FINAL`) before mutating `FluidModifier`.
- Support `FluidFlowSettings` (`SMOKE`, `FIRE`, `BOTH`, `LIQUID`; `INFLOW`, `OUTFLOW`, `GEOMETRY`) and `FluidEffectorSettings` (`COLLISION`, `GUIDE`) on mesh objects.
- Support bounded fluid bake operations (`bake_all`, `bake_data`, `bake_mesh`, `bake_noise`, `bake_particles`, `free_all`, `pause_bake`) via `bpy.ops.fluid.*`.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `resolution` outside `4..512` or unsupported `domain_type`/`cache_type`: reject with `ValueError`.
- Fluid bake invoked on an object without a `DOMAIN` fluid modifier: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsFluidRequestVO` (object name, enabled flag, fluid role, domain/flow/effector type, resolution, cache type, bake target) |
| **Output** | `SimulationStateVO` or `SimulationMutationVO` reflecting fluid modifier or bake status |
| **Protocol** | `IPhysicsFluidProtocol` |
| **Method** | `configure_fluid_domain`, `configure_fluid_flow`, `configure_fluid_effector`, `bake_fluid` |
| **Event** | `physics.fluid.configured` |
| **Error** | `ValueError` for non-mesh object, out-of-range resolution, or missing domain modifier on bake; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh cube object | Caller invokes `configure_fluid_domain` with `domain_type="LIQUID"`, `resolution=64` | `FLUID` domain modifier is configured and `changed=True` |
| Mesh object | Caller sets `resolution=2048` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Fluid configuration latency | <= 250ms |
| Resolution bounds validation accuracy | 100% |

### FR-Physics-007: Particles

**Description:** Configure and inspect emitter/hair particle systems, physics integrators, and boid flocking rules (`ParticleSystem`, `ParticleSettings`, `ParticleSystemModifier`, `BoidSettings`, `BoidState`, `BoidRule*`, `bpy.ops.particle.*`).

#### Business Logic
- Validate mesh object existence and enforce bounded `count` (`1..1000000`), `frame_start`/`frame_end` (`-100000..100000`, `frame_end > frame_start`), `lifetime` (`0.1..100000`), and `physics_type` (`NEWTON`, `KEYED`, `BOIDS`, `FLUID`).
- Support configuring hair/emitter type (`EMITTER`, `HAIR`) and `BoidSettings` rules (`GOAL`, `AVOID`, `AVOID_COLLISION`, `FOLLOW_LEADER`, `AVERAGE_SPEED`, `FIGHT`) when `physics_type="BOIDS"`.
- Return bounded particle system summaries (`<= 16` systems per object) on state inspection.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- `frame_end <= frame_start` or `count` outside `1..1000000`: reject with `ValueError`.
- Boid rule configuration requested when `physics_type` is not `BOIDS`: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsParticleRequestVO` (object name, enabled flag, particle type, count, frame range, lifetime, physics type, boid rules) |
| **Output** | `SimulationStateVO` or `SimulationMutationVO` with particle system state |
| **Protocol** | `IPhysicsParticlesProtocol` |
| **Method** | `configure_particle_system`, `configure_boid_rules` |
| **Event** | `physics.particles.configured` |
| **Error** | `ValueError` for non-mesh object, invalid frame/count bounds, or mismatched boid state; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh emitter object | Caller invokes `configure_particle_system` with `count=500`, `physics_type="NEWTON"` | Particle system is created/updated with 500 particles and `changed=True` |
| Mesh object | Caller sets `frame_start=100`, `frame_end=50` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Particle system configuration latency | <= 250ms |
| Particle count and frame bounds rejection rate | 100% |

### FR-Physics-008: Dynamic Paint

**Description:** Configure and bake surface-based dynamic paint canvases, brushes, and output surfaces (`DynamicPaintModifier`, `DynamicPaintCanvasSettings`, `DynamicPaintBrushSettings`, `DynamicPaintSurface`, `bpy.ops.dpaint.*`).

#### Business Logic
- Validate mesh object existence and attach `DYNAMIC_PAINT` modifier configured as `CANVAS` or `BRUSH`.
- Manage `DynamicPaintSurface` entries (`PAINT`, `DISPLACE`, `WAVE`, `WEIGHT`) with validated frame ranges, sub-steps, and surface format (`VERTEX`, `IMAGE_SEQUENCE`).
- Support baking dynamic paint image sequences or vertex caches (`bpy.ops.dpaint.bake`) within bounded frame ranges.

#### Edge Cases
- Target object is not a mesh or does not exist: raise `ValueError`.
- Unsupported surface type or negative brush radius/alpha: reject with `ValueError`.
- Dynamic paint bake invoked when no `CANVAS` surface exists on the object: reject with `ValueError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsDynamicPaintRequestVO` (object name, enabled flag, role `CANVAS`/`BRUSH`, surface type, brush alpha/radius, frame range) |
| **Output** | `PhysicsMutationVO` reflecting dynamic paint canvas, brush, or bake state |
| **Protocol** | `IPhysicsDynamicPaintProtocol` |
| **Method** | `configure_dynamic_paint_canvas`, `configure_dynamic_paint_brush`, `bake_dynamic_paint` |
| **Event** | `physics.dynamic_paint.configured` |
| **Error** | `ValueError` for non-mesh object, unsupported surface type, or missing canvas on bake; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Mesh plane object | Caller invokes `configure_dynamic_paint_canvas` with `surface_type="WAVE"` | `DYNAMIC_PAINT` canvas modifier with wave surface is added and `changed=True` |
| Mesh object without canvas | Caller invokes `bake_dynamic_paint` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Dynamic paint configuration latency | <= 250ms |
| Invalid surface/brush parameter rejection rate | 100% |

### FR-Physics-009: Cache

**Description:** Inspect, bake, and clear scene-wide physics point caches across cloth, soft body, fluid, dynamic paint, and particle simulations (`PointCache`, `bpy.ops.ptcache.*`).

#### Business Logic
- Inspect `PointCache` and modifier cache status across up to `1000` scene objects and `32` modifiers per object, returning up to `100` bounded cache entries.
- Execute scene-wide or per-cache `ptcache.bake_all` / `ptcache.bake` within validated frame bounds (`-100000..100000`, `frame_end >= frame_start`) and restore scene frame bounds afterward.
- Clear baked caches via `ptcache.free_bake_all` / `ptcache.free_bake` idempotently.

#### Edge Cases
- `frame_end < frame_start` or frame outside `-100000..100000`: reject with `ValueError` before mutating scene frame bounds.
- Scene contains more than `100` cached modifiers: truncate `cache_states` deterministically at `100` entries.
- Gateway error during bake: restore original `scene.frame_start` and `scene.frame_end` in a `finally` block and raise `RuntimeError`.

#### Technical Specification
| Aspect | Detail |
|--------|--------|
| **Input** | `PhysicsCacheRequestVO` (optional `frame_start`, `frame_end`, optional target object/modifier name, bake/clear action) |
| **Output** | `SimulationCacheStatusVO` or `PhysicsMutationVO` with frame range and cache bake status |
| **Protocol** | `IPhysicsCacheProtocol` |
| **Method** | `get_simulation_cache_status`, `bake`, `clear_bake` |
| **Event** | `physics.cache.updated` |
| **Error** | `ValueError` for invalid frame range; `RuntimeError` on gateway failure |

#### Test
| Context | When Action | Then Observable Result |
|---------|-------------|------------------------|
| Scene with active cloth modifier | Caller invokes `bake(frame_start=1, frame_end=24)` | Point caches are baked for frames `1..24`, original scene frame range is restored, and `changed=True` |
| Scene with any state | Caller invokes `bake(frame_start=50, frame_end=10)` | Operation fails with `ValueError` |

#### Metric
| Target Metric | Value |
|---------------|-------|
| Cache status inspection latency | <= 250ms |
| Scene frame-range restoration accuracy | 100% |

## Public Interface

| Aspect | Detail |
|---|---|
| Agent | `PhysicsOrchestrator` |
| Aggregate | `IWaveFeatureAggregate` |
| Method | `get_state`, `configure_rigid_body`, `configure_cloth`, `bake`, `clear_bake`, `get_simulation_state`, `get_simulation_cache_status`, `configure_particle_system`, `configure_force_field`, `configure_fluid_domain`, `execute` |
| Request | `PhysicsRigidBodyRequestVO`, `PhysicsClothRequestVO`, `PhysicsSoftBodyRequestVO`, `PhysicsCollisionRequestVO`, `PhysicsForceFieldRequestVO`, `PhysicsFluidRequestVO`, `PhysicsParticleRequestVO`, `PhysicsDynamicPaintRequestVO`, `PhysicsCacheRequestVO` |
| Response | `PhysicsStateVO`, `PhysicsMutationVO`, `SimulationStateVO`, `SimulationMutationVO`, `SimulationCacheStatusVO` |

## Reference

| Artifact | Purpose | Link |
|---|---|---|
| PRD | Business goals, user stories, and scope | [PRD.md](../../PRD.md) |
| Backlog | Task tracking, epics, and implementation status | [BACKLOG.md](BACKLOG.md) |
| Roadmap | Timeline, phasing, and dependencies | [ROADMAP.md](../../ROADMAP.md) |
| Architecture | System boundaries, tech stack, and infra | [ARCHITECTURE.md](../../ARCHITECTURE.md) |
