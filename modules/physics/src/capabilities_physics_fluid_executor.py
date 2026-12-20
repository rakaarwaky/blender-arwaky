"""Fluid & smoke simulation capability executor (FR-Physics-006)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsFluidProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_FLUID_BAKE_TARGETS,
    ALLOWED_FLUID_CACHE_TYPES,
    ALLOWED_FLUID_DOMAIN_TYPES,
    ALLOWED_FLUID_EFFECTOR_TYPES,
    ALLOWED_FLUID_FLOW_BEHAVIORS,
    ALLOWED_FLUID_FLOW_TYPES,
    MAX_FLUID_RESOLUTION,
    MIN_FLUID_RESOLUTION,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsFluidRequestVO,
    SimulationMutationVO,
)
from modules.physics.src.utility_physics_sim_cache_builder import (
    build_fluid_bake_code,
    build_fluid_domain_code,
    build_fluid_effector_code,
    build_fluid_flow_code,
)


class PhysicsFluidExecutor(IPhysicsFluidProtocol):
    """Execute Mantaflow fluid & smoke operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def configure_fluid_domain(
        self,
        object_name: str,
        enabled: bool,
        domain_type: str = "LIQUID",
        resolution: int = 64,
        cache_type: str = "REPLAY",
    ) -> SimulationMutationVO:
        normalized_domain = str(domain_type).upper()
        if normalized_domain not in ALLOWED_FLUID_DOMAIN_TYPES:
            raise ValueError(f"Unsupported fluid domain type: {normalized_domain}")
        normalized_res = int(resolution)
        if not MIN_FLUID_RESOLUTION <= normalized_res <= MAX_FLUID_RESOLUTION:
            raise ValueError(f"resolution must be between {MIN_FLUID_RESOLUTION} and {MAX_FLUID_RESOLUTION}")
        normalized_cache = str(cache_type).upper()
        if normalized_cache not in ALLOWED_FLUID_CACHE_TYPES:
            raise ValueError(f"Unsupported fluid cache type: {normalized_cache}")
        request = PhysicsFluidRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            role="DOMAIN",
            domain_type=normalized_domain,
            resolution=normalized_res,
            cache_type=normalized_cache,
        )
        result = await self._execute(build_fluid_domain_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_fluid_domain")),
            fluid_domain_type=str(result["fluid_domain_type"]) if result.get("fluid_domain_type") else None,
            message=str(result.get("message", "")),
        )

    async def configure_fluid_flow(
        self,
        object_name: str,
        enabled: bool,
        flow_type: str = "LIQUID",
        flow_behavior: str = "INFLOW",
    ) -> SimulationMutationVO:
        normalized_flow = str(flow_type).upper()
        if normalized_flow not in ALLOWED_FLUID_FLOW_TYPES:
            raise ValueError(f"Unsupported fluid flow type: {normalized_flow}")
        normalized_behavior = str(flow_behavior).upper()
        if normalized_behavior not in ALLOWED_FLUID_FLOW_BEHAVIORS:
            raise ValueError(f"Unsupported fluid flow behavior: {normalized_behavior}")
        request = PhysicsFluidRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            role="FLOW",
            flow_type=normalized_flow,
            flow_behavior=normalized_behavior,
        )
        result = await self._execute(build_fluid_flow_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "configure_fluid_flow")),
            fluid_domain_type=str(result["fluid_domain_type"]) if result.get("fluid_domain_type") else None,
            message=str(result.get("message", "")),
        )

    async def configure_fluid_effector(
        self,
        object_name: str,
        enabled: bool,
        effector_type: str = "COLLISION",
    ) -> SimulationMutationVO:
        normalized_effector = str(effector_type).upper()
        if normalized_effector not in ALLOWED_FLUID_EFFECTOR_TYPES:
            raise ValueError(f"Unsupported fluid effector type: {normalized_effector}")
        request = PhysicsFluidRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            role="EFFECTOR",
            effector_type=normalized_effector,
        )
        result = await self._execute(build_fluid_effector_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "configure_fluid_effector")),
            fluid_domain_type=str(result["fluid_domain_type"]) if result.get("fluid_domain_type") else None,
            message=str(result.get("message", "")),
        )

    async def bake_fluid(
        self,
        object_name: str,
        bake_target: str = "bake_all",
    ) -> SimulationMutationVO:
        normalized_target = str(bake_target).lower()
        if normalized_target not in ALLOWED_FLUID_BAKE_TARGETS:
            raise ValueError(f"Unsupported fluid bake target: {normalized_target}")
        request = PhysicsFluidRequestVO(
            object_name=str(object_name),
            bake_target=normalized_target,
        )
        result = await self._execute(build_fluid_bake_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "bake_fluid")),
            fluid_domain_type=str(result["fluid_domain_type"]) if result.get("fluid_domain_type") else None,
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
