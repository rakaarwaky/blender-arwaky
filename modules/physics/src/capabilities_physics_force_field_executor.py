"""Force field capability executor (FR-Physics-005)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsForceFieldProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_FORCE_FIELD_TYPES,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsForceFieldRequestVO,
    SimulationMutationVO,
    SimulationStateVO,
)
from modules.physics.src.utility_physics_rigid_cloth_builder import (
    build_force_field_configure_code,
    build_force_field_state_code,
)


class PhysicsForceFieldExecutor(IPhysicsForceFieldProtocol):
    """Execute force field & wind/vortex operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def get_force_field_state(self, object_name: str) -> SimulationStateVO:
        request = PhysicsForceFieldRequestVO(object_name=str(object_name))
        result = await self._execute(build_force_field_state_code(request))
        return SimulationStateVO(
            object_name=str(result.get("object_name", object_name)),
            particle_system_count=0,
            particle_systems=(),
            force_field_enabled=bool(result.get("force_field_enabled", False)),
            force_field_type=str(result["force_field_type"]) if result.get("force_field_type") else None,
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
        normalized_strength = float(strength)
        if not math.isfinite(normalized_strength) or not -1.0e6 <= normalized_strength <= 1.0e6:
            raise ValueError("strength must be between -1000000 and 1000000")
        normalized_noise = float(noise)
        if not math.isfinite(normalized_noise) or not 0.0 <= normalized_noise <= 1.0e6:
            raise ValueError("noise must be between 0.0 and 1000000")
        request = PhysicsForceFieldRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            field_type=normalized_type,
            strength=normalized_strength,
            noise=normalized_noise,
            flow=float(flow),
            distance_min=float(distance_min),
            distance_max=float(distance_max),
        )
        result = await self._execute(build_force_field_configure_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_force_field")),
            force_field_type=str(result["force_field_type"]) if result.get("force_field_type") else None,
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
