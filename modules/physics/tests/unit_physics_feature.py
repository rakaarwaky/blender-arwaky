from __future__ import annotations

import ast
import math
from typing import Any

import pytest

from modules.physics.src.capabilities_physics_cache_executor import PhysicsCacheExecutor
from modules.physics.src.capabilities_physics_cloth_executor import PhysicsClothExecutor
from modules.physics.src.capabilities_physics_collision_executor import PhysicsCollisionExecutor
from modules.physics.src.capabilities_physics_dynamic_paint_executor import PhysicsDynamicPaintExecutor
from modules.physics.src.capabilities_physics_fluid_executor import PhysicsFluidExecutor
from modules.physics.src.capabilities_physics_force_field_executor import PhysicsForceFieldExecutor
from modules.physics.src.capabilities_physics_particles_executor import PhysicsParticlesExecutor
from modules.physics.src.capabilities_physics_rigid_body_executor import PhysicsRigidBodyExecutor
from modules.physics.src.capabilities_physics_soft_body_executor import PhysicsSoftBodyExecutor
from modules.physics.src.root_physics_container import create_physics_feature
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCacheRequestVO,
    PhysicsClothRequestVO,
    PhysicsCollisionRequestVO,
    PhysicsDynamicPaintRequestVO,
    PhysicsFluidRequestVO,
    PhysicsForceFieldRequestVO,
    PhysicsParticleRequestVO,
    PhysicsRigidBodyRequestVO,
    PhysicsSoftBodyRequestVO,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_cloth_collision_code,
    build_cloth_configure_code,
    build_cloth_state_code,
    build_collision_configure_code,
    build_collision_state_code,
    build_force_field_configure_code,
    build_force_field_state_code,
    build_rigid_body_bake_code,
    build_rigid_body_configure_code,
    build_rigid_body_constraint_code,
    build_rigid_body_state_code,
    build_soft_body_configure_code,
    build_soft_body_state_code,
)
from modules.physics.src.utility_physics_sim_cache_builder import (
    build_boid_rules_code,
    build_cache_bake_code,
    build_cache_clear_code,
    build_cache_status_code,
    build_dynamic_paint_bake_code,
    build_dynamic_paint_brush_code,
    build_dynamic_paint_canvas_code,
    build_fluid_bake_code,
    build_fluid_domain_code,
    build_fluid_effector_code,
    build_fluid_flow_code,
    build_particle_configure_code,
    build_simulation_state_code,
)


class FakeGateway:
    def __init__(self, result: Any) -> None:
        self.result = result
        self.codes: list[str] = []

    async def execute_blender_code(self, code: str) -> Any:
        self.codes.append(code)
        return self.result


@pytest.mark.asyncio
async def test_physics_state_returns_rigid_body_and_cloth_models() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Cube",
            "rigid_body_enabled": True,
            "rigid_body_type": "ACTIVE",
            "rigid_body_mass": 2.0,
            "rigid_body_kinematic": False,
            "rigid_body_collision_shape": "BOX",
            "cloth_enabled": False,
            "cloth_quality": None,
            "cloth_pin_group": None,
        }
    )

    result = await create_physics_feature(gateway).get_state("Cube")

    assert result.rigid_body_enabled is True
    assert result.rigid_body_type == "ACTIVE"
    assert result.rigid_body_mass == 2.0
    assert result.rigid_body_collision_shape == "BOX"
    assert result.cloth_enabled is False


@pytest.mark.asyncio
async def test_rigid_body_configure_constraint_and_bake() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Cube",
            "changed": True,
            "operation": "configure_rigid_body",
            "body_type": "ACTIVE",
            "mass": 3.5,
            "message": "configured",
        }
    )
    orchestrator = create_physics_feature(gateway)

    mut = await orchestrator.configure_rigid_body("Cube", True, "active", 3.5, False, "box")
    assert mut.changed is True
    assert mut.body_type == "ACTIVE"
    assert mut.mass == 3.5

    constraint_mut = await orchestrator.configure_rigid_body_constraint("Cube", "Anchor", "hinge", True)
    assert constraint_mut.changed is True

    bake_mut = await orchestrator.bake_rigid_body_keyframes(1, 50)
    assert bake_mut.frame_start == 1
    assert bake_mut.frame_end == 50


@pytest.mark.asyncio
async def test_physics_rejects_invalid_rigid_body_inputs_before_gateway() -> None:
    gateway = FakeGateway({})
    executor = PhysicsRigidBodyExecutor(gateway)

    with pytest.raises(ValueError, match="Unsupported rigid body type"):
        await executor.configure_rigid_body("Cube", True, "SOFT")
    with pytest.raises(ValueError, match="mass must be a finite number"):
        await executor.configure_rigid_body("Cube", True, "ACTIVE", mass=math.nan)
    with pytest.raises(ValueError, match="Unsupported collision shape"):
        await executor.configure_rigid_body("Cube", True, "ACTIVE", collision_shape="INVALID")
    with pytest.raises(ValueError, match="different objects"):
        await executor.configure_rigid_body_constraint("Cube", "Cube", "FIXED", True)
    with pytest.raises(ValueError, match="frame_end"):
        await executor.bake_rigid_body_keyframes(100, 10)

    assert gateway.codes == []


@pytest.mark.asyncio
async def test_cloth_configure_collision_and_validation() -> None:
    gateway = FakeGateway(
        {
            "object_name": "ClothPlane",
            "cloth_enabled": True,
            "cloth_quality": 8,
            "cloth_pin_group": "Pin",
            "cloth_use_collision": True,
            "cloth_use_self_collision": True,
            "changed": True,
            "quality": 8,
            "message": "ok",
        }
    )
    orchestrator = create_physics_feature(gateway)

    state = await orchestrator.get_cloth_state("ClothPlane")
    assert state.cloth_enabled is True
    assert state.cloth_quality == 8

    mut = await orchestrator.configure_cloth("ClothPlane", True, quality=8, pin_group="Pin", mass=0.4)
    assert mut.operation == "configure_cloth"
    assert mut.quality == 8

    col_mut = await orchestrator.configure_cloth_collision("ClothPlane", True, True, 0.02, 0.01)
    assert col_mut.changed is True

    with pytest.raises(ValueError, match="quality must be between"):
        await PhysicsClothExecutor(gateway).configure_cloth("Cube", True, 81)
    with pytest.raises(ValueError, match="collision distances must be positive"):
        await PhysicsClothExecutor(gateway).configure_cloth_collision("Cube", True, True, distance_min=0.0)


@pytest.mark.asyncio
async def test_soft_body_and_collision_executors() -> None:
    gateway = FakeGateway(
        {
            "object_name": "Jelly",
            "soft_body_enabled": True,
            "soft_body_mass": 2.0,
            "soft_body_friction": 0.4,
            "soft_body_goal_default": 0.8,
            "collision_enabled": True,
            "collision_damping": 0.2,
            "collision_thickness_outer": 0.03,
            "collision_thickness_inner": 0.1,
            "collision_cloth_friction": 4.0,
            "collision_absorption": 0.1,
            "changed": True,
            "mass": 2.0,
            "message": "ok",
        }
    )
    orchestrator = create_physics_feature(gateway)

    sb_state = await orchestrator.get_soft_body_state("Jelly")
    assert sb_state.soft_body_enabled is True
    sb_mut = await orchestrator.configure_soft_body("Jelly", True, mass=2.0)
    assert sb_mut.mass == 2.0

    col_state = await orchestrator.get_collision_state("Jelly")
    assert col_state.collision_enabled is True
    col_mut = await orchestrator.configure_collision("Jelly", True)
    assert col_mut.changed is True

    with pytest.raises(ValueError, match="mass must be a finite number"):
        await PhysicsSoftBodyExecutor(gateway).configure_soft_body("Jelly", True, mass=math.inf)
    with pytest.raises(ValueError, match="thickness_outer must be between"):
        await PhysicsCollisionExecutor(gateway).configure_collision("Jelly", True, thickness_outer=5.0)


@pytest.mark.asyncio
async def test_force_field_fluid_particles_and_dynamic_paint() -> None:
    gateway = FakeGateway(
        {
            "object_name": "SimObj",
            "changed": True,
            "force_field_enabled": True,
            "force_field_type": "WIND",
            "force_field_strength": 10.0,
            "fluid_domain_enabled": True,
            "fluid_domain_type": "LIQUID",
            "fluid_resolution": 32,
            "fluid_cache_type": "REPLAY",
            "particle_systems": [
                {
                    "name": "ParticleSettings",
                    "count": 100,
                    "frame_start": 1,
                    "frame_end": 120,
                    "lifetime": 40.0,
                    "physics_type": "NEWTON",
                }
            ],
            "particle_system_name": "ParticleSettings",
            "message": "ok",
        }
    )
    orchestrator = create_physics_feature(gateway)

    ff_state = await orchestrator.get_force_field_state("SimObj")
    assert ff_state.force_field_type == "WIND"
    ff_mut = await orchestrator.configure_force_field("SimObj", True, "WIND", 10.0, 0.2, 1.0, 0.5, 5.0)
    assert ff_mut.force_field_type == "WIND"

    assert (await orchestrator.configure_fluid_domain("SimObj", True, "LIQUID", 64, "REPLAY")).changed is True
    assert (await orchestrator.configure_fluid_flow("SimObj", True, "LIQUID", "INFLOW")).changed is True
    assert (await orchestrator.configure_fluid_effector("SimObj", True, "COLLISION")).changed is True
    assert (await orchestrator.bake_fluid("SimObj", "bake_all")).changed is True

    sim_state = await orchestrator.get_simulation_state("SimObj")
    assert sim_state.particle_system_count == 1
    assert (await orchestrator.configure_particle_system("SimObj", True, 500, 1, 100, 30.0)).changed is True
    assert (await orchestrator.configure_boid_rules("SimObj", ["GOAL", "AVOID"])).changed is True

    assert (await orchestrator.configure_dynamic_paint_canvas("SimObj", True)).changed is True
    assert (await orchestrator.configure_dynamic_paint_brush("SimObj", True, 0.8, 0.3)).changed is True
    assert (await orchestrator.bake_dynamic_paint("SimObj", 1, 50)).frame_end == 50

    with pytest.raises(ValueError, match="Unsupported force field type"):
        await PhysicsForceFieldExecutor(gateway).configure_force_field("Cube", True, field_type="UNKNOWN")
    with pytest.raises(ValueError, match="non-negative"):
        await PhysicsForceFieldExecutor(gateway).configure_force_field("Cube", True, distance_min=-1.0)
    with pytest.raises(ValueError, match="resolution must be between"):
        await PhysicsFluidExecutor(gateway).configure_fluid_domain("Cube", True, resolution=513)
    with pytest.raises(ValueError, match="count must be between"):
        await PhysicsParticlesExecutor(gateway).configure_particle_system("Cube", True, count=1_000_001)
    with pytest.raises(ValueError, match="Unsupported boid rule type"):
        await PhysicsParticlesExecutor(gateway).configure_boid_rules("Cube", ["UNKNOWN"])
    with pytest.raises(ValueError, match="paint_alpha must be between"):
        await PhysicsDynamicPaintExecutor(gateway).configure_dynamic_paint_brush("Cube", True, paint_alpha=1.5)


@pytest.mark.asyncio
async def test_physics_cache_status_bake_and_clear() -> None:
    gateway = FakeGateway(
        {
            "frame_start": 1,
            "frame_end": 120,
            "current_frame": 24,
            "cache_states": [{"object_name": "Cube", "modifier_type": "CLOTH", "is_baked": False}],
            "changed": True,
            "operation": "bake_physics_simulation",
            "message": "ok",
        }
    )
    orchestrator = create_physics_feature(gateway)

    status = await orchestrator.get_simulation_cache_status()
    assert status.frame_end == 120
    assert status.current_frame == 24
    assert status.cache_states[0]["modifier_type"] == "CLOTH"

    baked = await orchestrator.bake(1, 24)
    assert baked.operation == "bake_physics_simulation"
    assert baked.frame_end == 120

    cleared = await orchestrator.clear_bake("Cube", "Cloth")
    assert cleared.changed is True
    assert "Cube" in gateway.codes[-1]

    with pytest.raises(ValueError, match="provided together"):
        await PhysicsCacheExecutor(gateway).bake(frame_start=1, frame_end=None)


@pytest.mark.asyncio
async def test_gateway_non_mapping_raises_runtime_error() -> None:
    gateway = FakeGateway("not-a-dict")
    with pytest.raises(RuntimeError, match="non-object physics result"):
        await PhysicsCacheExecutor(gateway).get_simulation_cache_status()


def test_all_builder_scripts_parse_and_avoid_known_bugs() -> None:
    scripts = [
        build_rigid_body_state_code(PhysicsRigidBodyRequestVO(object_name="Cube")),
        build_rigid_body_configure_code(PhysicsRigidBodyRequestVO(object_name="Cube", enabled=True)),
        build_rigid_body_constraint_code(
            PhysicsRigidBodyRequestVO(object_name="Cube", target_object="Target", enabled=True)
        ),
        build_rigid_body_bake_code(PhysicsCacheRequestVO(frame_start=1, frame_end=24)),
        build_cloth_state_code(PhysicsClothRequestVO(object_name="Cloth")),
        build_cloth_configure_code(
            PhysicsClothRequestVO(
                object_name="Cloth",
                enabled=True,
                pin_group="Pin",
                mass=0.5,
                tension_stiffness=15.0,
                bending_stiffness=0.5,
                damping=0.1,
            )
        ),
        build_cloth_collision_code(PhysicsClothRequestVO(object_name="Cloth", enabled=True)),
        build_soft_body_state_code(PhysicsSoftBodyRequestVO(object_name="Soft")),
        build_soft_body_configure_code(
            PhysicsSoftBodyRequestVO(object_name="Soft", enabled=True, vertex_group_goal="Goal")
        ),
        build_collision_state_code(PhysicsCollisionRequestVO(object_name="Wall")),
        build_collision_configure_code(PhysicsCollisionRequestVO(object_name="Wall", enabled=True)),
        build_force_field_state_code(PhysicsForceFieldRequestVO(object_name="Wind")),
        build_force_field_configure_code(
            PhysicsForceFieldRequestVO(object_name="Wind", enabled=True, flow=1.0, distance_min=0.5, distance_max=5.0)
        ),
        build_simulation_state_code("Sim"),
        build_particle_configure_code(PhysicsParticleRequestVO(object_name="Sim", enabled=True)),
        build_boid_rules_code(PhysicsParticleRequestVO(object_name="Sim", boid_rules=("GOAL", "AVOID"))),
        build_fluid_domain_code(PhysicsFluidRequestVO(object_name="Domain", enabled=True)),
        build_fluid_flow_code(PhysicsFluidRequestVO(object_name="Flow", enabled=True)),
        build_fluid_effector_code(PhysicsFluidRequestVO(object_name="Effector", enabled=True)),
        build_fluid_bake_code(PhysicsFluidRequestVO(object_name="Domain", bake_target="bake_all")),
        build_dynamic_paint_canvas_code(PhysicsDynamicPaintRequestVO(object_name="Canvas", enabled=True)),
        build_dynamic_paint_brush_code(PhysicsDynamicPaintRequestVO(object_name="Brush", enabled=True)),
        build_dynamic_paint_bake_code(PhysicsDynamicPaintRequestVO(object_name="Canvas")),
        build_cache_status_code(),
        build_cache_bake_code(PhysicsCacheRequestVO(frame_start=1, frame_end=24, object_name="Cube")),
        build_cache_clear_code(PhysicsCacheRequestVO(object_name="Cube", modifier_name="Cloth")),
        build_cache_clear_code(None),
    ]

    for script in scripts:
        ast.parse(script)
        assert "Object not found: {obj.name}" not in script
        assert "__OBJECT_NAME__" not in script
        assert "__ENABLED__" not in script

    assert "collision_shape" in scripts[0]
    assert "collision_margin" not in scripts[0]
    assert "bpy.ops.fluid.bake_all()" in scripts[19]
    assert "canvas_surfaces" in scripts[20]
    assert "boid_settings.states" in scripts[15]
    assert "free_bake_all()" in scripts[26]
