"""Capability: Normals control executor (FR-Modeling-005)."""

from __future__ import annotations

from typing import Any

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.modeling.src.contract_modeling_protocol import IModelingNormalsProtocol
from modules.modeling.src.taxonomy_modeling_vo import MeshNormalsRequestVO, ModelingMutationVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_normals_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import validate_normals_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingNormalsExecutor(IModelingNormalsProtocol):
    """Capability for FR-Modeling-005: mesh normal orientation and shading control."""

    def __init__(self, code_executor: ICodeExecutionProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def recalculate_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Recalculate mesh face normals consistently."""
        return await self._run_normals(request, expected_op="recalculate_normals")

    async def flip_normals(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Flip mesh face normals."""
        return await self._run_normals(request, expected_op="flip_normals")

    async def set_shading(self, request: MeshNormalsRequestVO) -> ModelingMutationVO:
        """Configure smooth or flat shading and optional auto-smooth angle."""
        return await self._run_normals(request, expected_op="set_shading")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_normals(self, request: MeshNormalsRequestVO, expected_op: str) -> ModelingMutationVO:
        effective = (
            request
            if request.operation
            else MeshNormalsRequestVO(
                object_name=request.object_name,
                operation=expected_op,
                inside=request.inside,
                smooth=request.smooth,
                angle_degrees=request.angle_degrees,
            )
        )
        object_name, operation, angle = validate_normals_request(effective)
        if operation != expected_op:
            raise ValueError(f"Expected operation '{expected_op}', got '{operation}'")
        code = build_normals_code(
            object_name=object_name,
            operation=operation,
            inside=effective.inside,
            smooth=effective.smooth,
            angle_degrees=angle,
        )
        data = await self._execute(code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", True)),
            message=str(data.get("message", f"Normals {operation} completed")),
        )

    async def _execute(self, code: str) -> dict[str, Any]:
        try:
            raw = await self._code_executor.execute_blender_code(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Gateway execution failed: {exc}") from exc
        return parse_gateway_result(raw)
