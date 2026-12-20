"""Physics baking, cache & timeline sync capability executor (FR-Physics-009)."""
# ─── Block 1: Module Declaration ───

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from modules.physics.src.contract_physics_protocol import IPhysicsCacheProtocol
from modules.physics.src.taxonomy_physics_constant import MAX_FRAME, MIN_FRAME
from modules.physics.src.taxonomy_physics_vo import (
    PhysicsCacheRequestVO,
    PhysicsMutationVO,
    SimulationCacheStatusVO,
)
from modules.physics.src.utility_physics_sim_cache_builder import (
    build_cache_bake_code,
    build_cache_clear_code,
    build_cache_status_code,
)


class PhysicsCacheExecutor(IPhysicsCacheProtocol):
    """Execute physics cache inspection, baking & clearing via the Blender gateway."""

    # ─── Block 2: Module Contract ───

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def get_simulation_cache_status(self) -> SimulationCacheStatusVO:
        result = await self._execute(build_cache_status_code())
        return SimulationCacheStatusVO(
            frame_start=int(result.get("frame_start", 1)),
            frame_end=int(result.get("frame_end", 250)),
            current_frame=int(result.get("current_frame", 1)),
            cache_states=tuple(dict(item) for item in result.get("cache_states", []) if isinstance(item, Mapping)),
        )

    async def bake(
        self,
        frame_start: int | None = None,
        frame_end: int | None = None,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO:
        start = None if frame_start is None else self._bounded_frame(frame_start)
        end = None if frame_end is None else self._bounded_frame(frame_end)
        if start is not None and end is not None and end < start:
            raise ValueError("frame_end must be greater than or equal to frame_start")
        request = PhysicsCacheRequestVO(
            frame_start=start,
            frame_end=end,
            object_name=object_name,
            modifier_name=modifier_name,
        )
        result = await self._execute(build_cache_bake_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "bake_physics_simulation")),
            frame_start=int(result["frame_start"]) if result.get("frame_start") is not None else start,
            frame_end=int(result["frame_end"]) if result.get("frame_end") is not None else end,
            message=str(result.get("message", "")),
        )

    async def clear_bake(
        self,
        object_name: str | None = None,
        modifier_name: str | None = None,
    ) -> PhysicsMutationVO:
        request = PhysicsCacheRequestVO(
            object_name=object_name,
            modifier_name=modifier_name,
        )
        result = await self._execute(build_cache_clear_code(request))
        return PhysicsMutationVO(
            object_name=str(result.get("object_name")) if result.get("object_name") else None,
            changed=bool(result.get("changed", True)),
            operation=str(result.get("operation", "clear_physics_bake")),
            message=str(result.get("message", "")),
        )

    @staticmethod
    def _bounded_frame(value: int) -> int:
        frame = int(value)
        if not MIN_FRAME <= frame <= MAX_FRAME:
            raise ValueError(f"frame must be between {MIN_FRAME} and {MAX_FRAME}")
        return frame

    # ─── Block 3: Module Helpers ───

    async def _execute(self, code: str) -> Mapping[str, Any]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object physics result")
        return result
