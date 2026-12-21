"""Collision & deflector surface capability executor (FR-Physics-004)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from modules.physics.src.contract_physics_protocol import IGatewayCodeExecutor, IPhysicsCollisionProtocol
from modules.physics.src.taxonomy_physics_constant import (
    MAX_CLOTH_FRICTION,
    MAX_COLLISION_THICKNESS,
    MIN_COLLISION_THICKNESS,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCollisionRequestVO,
    PhysicsCollisionStateVO,
    PhysicsMutationVO,
)
from modules.physics.src.utility_physics_executor_helper import (
    execute_gateway_code,
    non_empty_str,
    require_finite_float,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_collision_configure_code,
    build_collision_state_code,
)


class PhysicsCollisionExecutor(IPhysicsCollisionProtocol):
    """Execute collision deflector modifier operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: IGatewayCodeExecutor) -> None:
        self._code_executor = code_executor

    async def get_collision_state(self, object_name: str) -> PhysicsCollisionStateVO:
        request = PhysicsCollisionRequestVO(object_name=str(object_name))
        result = await execute_gateway_code(self._code_executor, build_collision_state_code(request))
        return PhysicsCollisionStateVO(
            object_name=str(result.get("object_name", object_name)),
            collision_enabled=bool(result.get("collision_enabled", False)),
            collision_damping=float(result["collision_damping"])
            if result.get("collision_damping") is not None
            else None,
            collision_thickness_outer=float(result["collision_thickness_outer"])
            if result.get("collision_thickness_outer") is not None
            else None,
            collision_thickness_inner=float(result["collision_thickness_inner"])
            if result.get("collision_thickness_inner") is not None
            else None,
            collision_cloth_friction=float(result["collision_cloth_friction"])
            if result.get("collision_cloth_friction") is not None
            else None,
            collision_absorption=float(result["collision_absorption"])
            if result.get("collision_absorption") is not None
            else None,
        )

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
        t_outer = require_finite_float(thickness_outer, "thickness_outer")
        t_inner = require_finite_float(thickness_inner, "thickness_inner")
        if not MIN_COLLISION_THICKNESS <= t_outer <= MAX_COLLISION_THICKNESS:
            raise ValueError(f"thickness_outer must be between {MIN_COLLISION_THICKNESS} and {MAX_COLLISION_THICKNESS}")
        if not MIN_COLLISION_THICKNESS <= t_inner <= MAX_COLLISION_THICKNESS:
            raise ValueError(f"thickness_inner must be between {MIN_COLLISION_THICKNESS} and {MAX_COLLISION_THICKNESS}")
        friction = require_finite_float(cloth_friction, "cloth_friction")
        if not 0.0 <= friction <= MAX_CLOTH_FRICTION:
            raise ValueError(f"cloth_friction must be between 0.0 and {MAX_CLOTH_FRICTION}")
        request = PhysicsCollisionRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            damping=require_finite_float(damping, "damping"),
            thickness_outer=t_outer,
            thickness_inner=t_inner,
            cloth_friction=friction,
            absorption=require_finite_float(absorption, "absorption"),
            use_culling=bool(use_culling),
            use_normal=bool(use_normal),
        )
        result = await execute_gateway_code(self._code_executor, build_collision_configure_code(request))
        return PhysicsMutationVO(
            object_name=non_empty_str(result.get("object_name")),
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_collision")),
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───
