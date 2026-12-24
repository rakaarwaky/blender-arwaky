"""Cloth simulation capability executor (FR-Physics-002)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from modules.physics.src.contract_physics_protocol import IGatewayCodeExecutor, IPhysicsClothProtocol
from modules.physics.src.taxonomy_physics_constant import (
    MAX_CLOTH_MASS,
    MAX_CLOTH_QUALITY,
    MAX_PIN_GROUP_LENGTH,
    MIN_CLOTH_MASS,
    MIN_CLOTH_QUALITY,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsClothRequestVO,
    PhysicsMutationVO,
    PhysicsStateVO,
)
from modules.physics.src.utility_physics_executor_helper import (
    execute_gateway_code,
    non_empty_str,
    require_finite_float,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_cloth_collision_code,
    build_cloth_configure_code,
    build_cloth_state_code,
)


class PhysicsClothExecutor(IPhysicsClothProtocol):
    """Execute cloth modifier & self-collision operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: IGatewayCodeExecutor) -> None:
        self._code_executor = code_executor

    async def get_cloth_state(self, object_name: str) -> PhysicsStateVO:
        request = PhysicsClothRequestVO(object_name=str(object_name))
        result = await execute_gateway_code(self._code_executor, build_cloth_state_code(request))
        return PhysicsStateVO(
            object_name=str(result.get("object_name", object_name)),
            rigid_body_enabled=False,
            rigid_body_type=None,
            rigid_body_mass=None,
            rigid_body_kinematic=None,
            cloth_enabled=bool(result.get("cloth_enabled", False)),
            cloth_quality=int(result["cloth_quality"]) if result.get("cloth_quality") is not None else None,
            cloth_pin_group=non_empty_str(result.get("cloth_pin_group")),
            cloth_use_collision=bool(result["cloth_use_collision"])
            if result.get("cloth_use_collision") is not None
            else None,
            cloth_use_self_collision=bool(result["cloth_use_self_collision"])
            if result.get("cloth_use_self_collision") is not None
            else None,
        )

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
        normalized_quality = int(quality)
        if not MIN_CLOTH_QUALITY <= normalized_quality <= MAX_CLOTH_QUALITY:
            raise ValueError(f"quality must be between {MIN_CLOTH_QUALITY} and {MAX_CLOTH_QUALITY}")
        if pin_group is not None and len(str(pin_group)) > MAX_PIN_GROUP_LENGTH:
            raise ValueError(f"pin_group must not exceed {MAX_PIN_GROUP_LENGTH} characters")
        normalized_mass = require_finite_float(mass, "mass") if mass is not None else None
        if normalized_mass is not None and not MIN_CLOTH_MASS <= normalized_mass <= MAX_CLOTH_MASS:
            raise ValueError(f"mass must be between {MIN_CLOTH_MASS} and {MAX_CLOTH_MASS}")
        norm_tension = (
            require_finite_float(tension_stiffness, "tension_stiffness") if tension_stiffness is not None else None
        )
        norm_bending = (
            require_finite_float(bending_stiffness, "bending_stiffness") if bending_stiffness is not None else None
        )
        norm_damping = require_finite_float(damping, "damping") if damping is not None else None
        request = PhysicsClothRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            quality=normalized_quality,
            pin_group=pin_group,
            mass=normalized_mass,
            tension_stiffness=norm_tension,
            bending_stiffness=norm_bending,
            damping=norm_damping,
        )
        result = await execute_gateway_code(self._code_executor, build_cloth_configure_code(request))
        return PhysicsMutationVO(
            object_name=non_empty_str(result.get("object_name")),
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_cloth")),
            quality=int(result["quality"]) if result.get("quality") is not None else None,
            message=str(result.get("message", "")),
        )

    async def configure_cloth_collision(
        self,
        object_name: str,
        use_collision: bool = True,
        use_self_collision: bool = False,
        distance_min: float = 0.015,
        self_distance_min: float = 0.015,
    ) -> PhysicsMutationVO:
        d_min = require_finite_float(distance_min, "distance_min")
        sd_min = require_finite_float(self_distance_min, "self_distance_min")
        if d_min <= 0.0 or sd_min <= 0.0:
            raise ValueError("collision distances must be positive")
        request = PhysicsClothRequestVO(
            object_name=str(object_name),
            enabled=bool(use_collision),
            use_collision=use_collision,
            use_self_collision=use_self_collision,
            distance_min=d_min,
            self_distance_min=sd_min,
        )
        result = await execute_gateway_code(self._code_executor, build_cloth_collision_code(request))
        return PhysicsMutationVO(
            object_name=non_empty_str(result.get("object_name")),
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "configure_cloth_collision")),
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───
