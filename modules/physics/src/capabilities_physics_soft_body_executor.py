"""Soft body physics capability executor (FR-Physics-003).

FR-Physics-003: soft body simulation
FR-Physics-004: collision deflector surfaces
FR-Physics-005: force fields & wind/vortices
FR-Physics-005: fluid & smoke (mantaflow)
FR-Physics-005: particle systems & boids
FR-Physics-006: dynamic paint canvas & brush
FR-Physics-007: physics baking, cache & timeline sync

Agent implements this aggregate.
Surface layers depend on this facade."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsSoftBodyProtocol
from modules.physics.src.taxonomy_physics_constant import (
    MAX_SOFT_BODY_MASS,
    MAX_SOFT_BODY_STEPS,
    MIN_SOFT_BODY_MASS,
    MIN_SOFT_BODY_STEPS,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsMutationVO,
    PhysicsSoftBodyRequestVO,
    PhysicsSoftBodyStateVO,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_soft_body_configure_code,
    build_soft_body_state_code,
)


class PhysicsSoftBodyExecutor(IPhysicsSoftBodyProtocol):
    """Execute soft body simulation operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def get_soft_body_state(self, object_name: str) -> PhysicsSoftBodyStateVO:
        request = PhysicsSoftBodyRequestVO(object_name=str(object_name))
        result = await self._execute(build_soft_body_state_code(request))
        return PhysicsSoftBodyStateVO(
            object_name=str(result.get("object_name", object_name)),
            soft_body_enabled=bool(result.get("soft_body_enabled", False)),
            soft_body_mass=float(result["soft_body_mass"]) if result.get("soft_body_mass") is not None else None,
            soft_body_friction=float(result["soft_body_friction"])
            if result.get("soft_body_friction") is not None
            else None,
            soft_body_goal_default=float(result["soft_body_goal_default"])
            if result.get("soft_body_goal_default") is not None
            else None,
        )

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
        normalized_mass = float(mass)
        if not MIN_SOFT_BODY_MASS <= normalized_mass <= MAX_SOFT_BODY_MASS:
            raise ValueError(f"mass must be between {MIN_SOFT_BODY_MASS} and {MAX_SOFT_BODY_MASS}")
        s_min = int(step_min)
        s_max = int(step_max)
        if not MIN_SOFT_BODY_STEPS <= s_min <= MAX_SOFT_BODY_STEPS:
            raise ValueError(f"step_min must be between {MIN_SOFT_BODY_STEPS} and {MAX_SOFT_BODY_STEPS}")
        if not MIN_SOFT_BODY_STEPS <= s_max <= MAX_SOFT_BODY_STEPS or s_max < s_min:
            raise ValueError("step_max must be >= step_min within valid bounds")
        request = PhysicsSoftBodyRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            mass=normalized_mass,
            friction=float(friction),
            speed=float(speed),
            goal_default=float(goal_default),
            pull=float(pull),
            push=float(push),
            damping=float(damping),
            step_min=s_min,
            step_max=s_max,
            vertex_group_goal=vertex_group_goal,
        )
        result = await self._execute(build_soft_body_configure_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_soft_body")),
            mass=float(result["mass"]) if result.get("mass") is not None else None,
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
