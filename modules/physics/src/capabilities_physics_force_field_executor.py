"""Force field capability executor (FR-Physics-005)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from modules.physics.src.contract_physics_protocol import IGatewayCodeExecutor, IPhysicsForceFieldProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_FORCE_FIELD_TYPES,
    MAX_FORCE_NOISE,
    MAX_FORCE_STRENGTH,
    MIN_FORCE_STRENGTH,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsForceFieldRequestVO,
    SimulationMutationVO,
    SimulationStateVO,
)
from modules.physics.src.utility_physics_executor_helper import (
    execute_gateway_code,
    non_empty_str,
    require_finite_float,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_force_field_configure_code,
    build_force_field_state_code,
)


class PhysicsForceFieldExecutor(IPhysicsForceFieldProtocol):
    """Execute force field & wind/vortex operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: IGatewayCodeExecutor) -> None:
        self._code_executor = code_executor

    async def get_force_field_state(self, object_name: str) -> SimulationStateVO:
        request = PhysicsForceFieldRequestVO(object_name=str(object_name))
        result = await execute_gateway_code(self._code_executor, build_force_field_state_code(request))
        return SimulationStateVO(
            object_name=str(result.get("object_name", object_name)),
            particle_system_count=0,
            particle_systems=(),
            force_field_enabled=bool(result.get("force_field_enabled", False)),
            force_field_type=non_empty_str(result.get("force_field_type")),
            force_field_strength=float(result["force_field_strength"])
            if result.get("force_field_strength") is not None
            else None,
            fluid_domain_enabled=False,
            fluid_domain_type=None,
            fluid_resolution=None,
            fluid_cache_type=None,
        )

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
        normalized_type = str(field_type).upper()
        if normalized_type not in ALLOWED_FORCE_FIELD_TYPES:
            raise ValueError(f"Unsupported force field type: {normalized_type}")
        normalized_strength = require_finite_float(strength, "strength")
        if not MIN_FORCE_STRENGTH <= normalized_strength <= MAX_FORCE_STRENGTH:
            raise ValueError(f"strength must be between {MIN_FORCE_STRENGTH} and {MAX_FORCE_STRENGTH}")
        normalized_noise = require_finite_float(noise, "noise")
        if not 0.0 <= normalized_noise <= MAX_FORCE_NOISE:
            raise ValueError(f"noise must be between 0.0 and {MAX_FORCE_NOISE}")
        norm_flow = require_finite_float(flow, "flow")
        norm_d_min = require_finite_float(distance_min, "distance_min")
        norm_d_max = require_finite_float(distance_max, "distance_max")
        if norm_d_min < 0.0 or norm_d_max < 0.0:
            raise ValueError("distance_min and distance_max must be non-negative")
        request = PhysicsForceFieldRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            field_type=normalized_type,
            strength=normalized_strength,
            noise=normalized_noise,
            flow=norm_flow,
            distance_min=norm_d_min,
            distance_max=norm_d_max,
        )
        result = await execute_gateway_code(self._code_executor, build_force_field_configure_code(request))
        return SimulationMutationVO(
            object_name=non_empty_str(result.get("object_name")),
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_force_field")),
            force_field_type=non_empty_str(result.get("force_field_type")),
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───
