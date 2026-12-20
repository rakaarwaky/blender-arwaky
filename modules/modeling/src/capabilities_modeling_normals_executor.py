"""Capability: Normals control executor (FR-Modeling-005)."""

from __future__ import annotations

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingNormalsProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import MeshNormalsRequestVO, ModelingMutationVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_normals_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_normals_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingNormalsExecutor(IModelingNormalsProtocol):
    """Capability for FR-Modeling-005: mesh normal orientation and shading control."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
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
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Normals {operation} completed")),
        )
