"""Rigid body physics capability executor (FR-Physics-001).

FR-Physics-001: rigid body dynamics & constraints
FR-Physics-002: cloth simulation & self-collision
FR-Physics-003: soft body simulation
FR-Physics-004: collision deflector surfaces
FR-Physics-004: force fields & wind/vortices
FR-Physics-005: fluid & smoke (mantaflow)
FR-Physics-005: particle systems & boids
FR-Physics-006: dynamic paint canvas & brush
FR-Physics-007: physics baking, cache & timeline sync

Agent implements this aggregate.
Surface layers depend on this facade."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsRigidBodyProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_BODY_TYPES,
    ALLOWED_COLLISION_SHAPES,
    ALLOWED_CONSTRAINT_TYPES,
    MAX_FRAME,
    MAX_RIGID_BODY_MASS,
    MIN_FRAME,
    MIN_RIGID_BODY_MASS,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCacheRequestVO,
    PhysicsMutationVO,
    PhysicsRigidBodyRequestVO,
    PhysicsStateVO,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_rigid_body_bake_code,
    build_rigid_body_configure_code,
    build_rigid_body_constraint_code,
    build_rigid_body_state_code,
)

# ─── Block 1: Module Declaration ───


class PhysicsRigidBodyExecutor(IPhysicsRigidBodyProtocol):
    """Execute rigid body dynamics & constraint operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def get_state(self, object_name: str) -> PhysicsStateVO:
        return await self.get_rigid_body_state(object_name)

    async def get_rigid_body_state(self, object_name: str) -> PhysicsStateVO:
        request = PhysicsRigidBodyRequestVO(object_name=str(object_name))
        result = await self._execute(build_rigid_body_state_code(request))
        return PhysicsStateVO(
            object_name=str(result.get("object_name", object_name)),
            rigid_body_enabled=bool(result.get("rigid_body_enabled", False)),
            rigid_body_type=str(result["rigid_body_type"]) if result.get("rigid_body_type") else None,
            rigid_body_mass=float(result["rigid_body_mass"]) if result.get("rigid_body_mass") is not None else None,
            rigid_body_kinematic=bool(result["rigid_body_kinematic"])
            if result.get("rigid_body_kinematic") is not None
            else None,
            cloth_enabled=bool(result.get("cloth_enabled", False)),
            cloth_quality=int(result["cloth_quality"]) if result.get("cloth_quality") is not None else None,
            cloth_pin_group=str(result["cloth_pin_group"]) if result.get("cloth_pin_group") else None,
            rigid_body_collision_shape=str(result["rigid_body_collision_shape"])
            if result.get("rigid_body_collision_shape") is not None
            else None,
        )

    async def configure_rigid_body(
        self,
        object_name: str,
        enabled: bool,
        body_type: str = "ACTIVE",
        mass: float = 1.0,
        kinematic: bool = False,
        collision_shape: str = "CONVEX_HULL",
    ) -> PhysicsMutationVO:
        normalized_type = str(body_type).upper()
        if normalized_type not in ALLOWED_BODY_TYPES:
            raise ValueError(f"Unsupported rigid body type: {normalized_type}")
        normalized_mass = float(mass)
        if not MIN_RIGID_BODY_MASS <= normalized_mass <= MAX_RIGID_BODY_MASS:
            raise ValueError(f"mass must be between {MIN_RIGID_BODY_MASS} and {MAX_RIGID_BODY_MASS}")
        normalized_shape = str(collision_shape).upper()
        if normalized_shape not in ALLOWED_COLLISION_SHAPES:
            raise ValueError(f"Unsupported collision shape: {normalized_shape}")
        request = PhysicsRigidBodyRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            body_type=normalized_type,
            mass=normalized_mass,
            kinematic=bool(kinematic),
            collision_shape=normalized_shape,
        )
        result = await self._execute(build_rigid_body_configure_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_rigid_body")),
            body_type=str(result["body_type"]) if result.get("body_type") else None,
            mass=float(result["mass"]) if result.get("mass") is not None else None,
            message=str(result.get("message", "")),
        )

    async def configure_rigid_body_constraint(
        self,
        object_name: str,
        target_object: str,
        constraint_type: str = "FIXED",
        enabled: bool = True,
    ) -> PhysicsMutationVO:
        normalized_constraint = str(constraint_type).upper()
        if normalized_constraint not in ALLOWED_CONSTRAINT_TYPES:
            raise ValueError(f"Unsupported rigid body constraint type: {normalized_constraint}")
        if str(object_name) == str(target_object):
            raise ValueError("Constraint source and target must be different objects")
        request = PhysicsRigidBodyRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            constraint_type=normalized_constraint,
            target_object=str(target_object),
        )
        result = await self._execute(build_rigid_body_constraint_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "configure_rigid_body_constraint")),
            body_type=str(result["body_type"]) if result.get("body_type") else None,
            message=str(result.get("message", "")),
        )

    async def bake_rigid_body_keyframes(
        self,
        frame_start: int = 1,
        frame_end: int = 250,
    ) -> PhysicsMutationVO:
        start = int(frame_start)
        end = int(frame_end)
        if not MIN_FRAME <= start <= MAX_FRAME or not MIN_FRAME <= end <= MAX_FRAME:
            raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
        if end < start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        request = PhysicsCacheRequestVO(frame_start=start, frame_end=end)
        result = await self._execute(build_rigid_body_bake_code(request))
        return PhysicsMutationVO(
            object_name=None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "bake_rigid_body_keyframes")),
            frame_start=int(result["frame_start"]) if result.get("frame_start") is not None else start,
            frame_end=int(result["frame_end"]) if result.get("frame_end") is not None else end,
            message=str(result.get("message", "")),
        )

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result

    # ─── Block 3: Module Helpers ───
