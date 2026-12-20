"""Particle systems & boids capability executor (FR-Physics-007)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsParticlesProtocol
from modules.physics.src.taxonomy_physics_constant import (
    ALLOWED_BOID_RULE_TYPES,
    ALLOWED_PARTICLE_PHYSICS_TYPES,
    ALLOWED_PARTICLE_TYPES,
    MAX_FRAME,
    MAX_PARTICLE_COUNT,
    MAX_PARTICLE_LIFETIME,
    MIN_FRAME,
    MIN_PARTICLE_COUNT,
    MIN_PARTICLE_LIFETIME,
)
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsParticleRequestVO,
    SimulationMutationVO,
    SimulationStateVO,
)
from modules.physics.src.utility_physics_sim_cache_builder import (
    build_boid_rules_code,
    build_particle_configure_code,
    build_simulation_state_code,
)


class PhysicsParticlesExecutor(IPhysicsParticlesProtocol):
    """Execute particle system & boid rule operations via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def get_simulation_state(self, object_name: str) -> SimulationStateVO:
        result = await self._execute(build_simulation_state_code(str(object_name)))
        particles = tuple(dict(item) for item in result.get("particle_systems", []) if isinstance(item, Mapping))
        return SimulationStateVO(
            object_name=str(result.get("object_name", object_name)),
            particle_system_count=len(particles),
            particle_systems=particles,
            force_field_enabled=bool(result.get("force_field_enabled", False)),
            force_field_type=str(result["force_field_type"]) if result.get("force_field_type") else None,
            force_field_strength=float(result["force_field_strength"])
            if result.get("force_field_strength") is not None
            else None,
            fluid_domain_enabled=bool(result.get("fluid_domain_enabled", False)),
            fluid_domain_type=str(result["fluid_domain_type"]) if result.get("fluid_domain_type") else None,
            fluid_resolution=int(result["fluid_resolution"]) if result.get("fluid_resolution") is not None else None,
            fluid_cache_type=str(result["fluid_cache_type"]) if result.get("fluid_cache_type") else None,
        )

    async def configure_particle_system(
        self,
        object_name: str,
        enabled: bool,
        count: int = 1000,
        frame_start: int = 1,
        frame_end: int = 200,
        lifetime: float = 50.0,
        physics_type: str = "NEWTON",
        particle_type: str = "EMITTER",
    ) -> SimulationMutationVO:
        normalized_count = int(count)
        if not MIN_PARTICLE_COUNT <= normalized_count <= MAX_PARTICLE_COUNT:
            raise ValueError(f"count must be between {MIN_PARTICLE_COUNT} and {MAX_PARTICLE_COUNT}")
        f_start = int(frame_start)
        f_end = int(frame_end)
        if not MIN_FRAME <= f_start <= MAX_FRAME or not MIN_FRAME <= f_end <= MAX_FRAME:
            raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
        if f_end <= f_start:
            raise ValueError("frame_end must be greater than frame_start")
        normalized_lifetime = float(lifetime)
        if (
            not math.isfinite(normalized_lifetime)
            or not MIN_PARTICLE_LIFETIME <= normalized_lifetime <= MAX_PARTICLE_LIFETIME
        ):
            raise ValueError(f"lifetime must be between {MIN_PARTICLE_LIFETIME} and {MAX_PARTICLE_LIFETIME}")
        normalized_physics = str(physics_type).upper()
        if normalized_physics not in ALLOWED_PARTICLE_PHYSICS_TYPES:
            raise ValueError(f"Unsupported particle physics type: {normalized_physics}")
        normalized_particle = str(particle_type).upper()
        if normalized_particle not in ALLOWED_PARTICLE_TYPES:
            raise ValueError(f"Unsupported particle type: {normalized_particle}")
        request = PhysicsParticleRequestVO(
            object_name=str(object_name),
            enabled=bool(enabled),
            particle_type=normalized_particle,
            count=normalized_count,
            frame_start=f_start,
            frame_end=f_end,
            lifetime=normalized_lifetime,
            physics_type=normalized_physics,
        )
        result = await self._execute(build_particle_configure_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", False)),
            operation=str(result.get("operation", "configure_particle_system")),
            particle_system_name=str(result["particle_system_name"]) if result.get("particle_system_name") else None,
            message=str(result.get("message", "")),
        )

    async def configure_boid_rules(
        self,
        object_name: str,
        rules: list[str] | tuple[str, ...] = ("GOAL",),
    ) -> SimulationMutationVO:
        normalized_rules: list[str] = []
        for rule in rules:
            upper_rule = str(rule).upper()
            if upper_rule not in ALLOWED_BOID_RULE_TYPES:
                raise ValueError(f"Unsupported boid rule type: {upper_rule}")
            normalized_rules.append(upper_rule)
        if not normalized_rules:
            raise ValueError("rules must contain at least one boid rule")
        request = PhysicsParticleRequestVO(
            object_name=str(object_name),
            boid_rules=tuple(normalized_rules),
        )
        result = await self._execute(build_boid_rules_code(request))
        return SimulationMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "configure_boid_rules")),
            particle_system_name=str(result["particle_system_name"]) if result.get("particle_system_name") else None,
            message=str(result.get("message", "")),
        )

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
