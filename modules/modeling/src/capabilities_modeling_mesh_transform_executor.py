"""Capability: Mesh transform executor (FR-Modeling-006)."""

from __future__ import annotations

from dataclasses import replace

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingMeshTransformProtocol,
)
from modules.modeling.src.taxonomy_modeling_constant import (
    ALLOWED_ORIGIN_TYPES,
    ALLOWED_SYMMETRIZE_AXES,
)
from modules.modeling.src.taxonomy_modeling_vo import MeshTransformRequestVO, ModelingMutationVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_transform_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_finite_vector3


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingMeshTransformExecutor(IModelingMeshTransformProtocol):
    """Capability for FR-Modeling-006: bounded mesh geometry transforms, origin, and symmetrize."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def transform_geometry(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Apply edit-mode geometry transforms (translate / rotate / scale)."""
        return await self._run_mesh_transform(request, expected_op="transform_geometry")

    async def set_origin(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Align object origin relative to mesh geometry or cursor."""
        return await self._run_mesh_transform(request, expected_op="set_origin")

    async def symmetrize_mesh(self, request: MeshTransformRequestVO) -> ModelingMutationVO:
        """Symmetrize mesh geometry along a validated axis."""
        return await self._run_mesh_transform(request, expected_op="symmetrize_mesh")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_mesh_transform(self, request: MeshTransformRequestVO, expected_op: str) -> ModelingMutationVO:
        object_name = str(request.object_name).strip()
        if not object_name:
            raise ValueError("object_name must be a non-empty string")
        effective = request if request.operation else replace(request, operation=expected_op)
        operation = str(effective.operation).strip().lower()
        if operation != expected_op:
            raise ValueError(f"Expected operation '{expected_op}', got '{operation}'")
        vector, origin_type, axis = self._validate_fields(effective, expected_op)
        code = build_mesh_transform_code(
            object_name=object_name,
            operation=operation,
            vector=vector,
            origin_type=origin_type,
            axis=axis,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Mesh transform {operation} completed")),
        )

    @staticmethod
    def _validate_fields(
        request: MeshTransformRequestVO, expected_op: str
    ) -> tuple[tuple[float, float, float], str, str]:
        """Validate mesh-transform fields without the operation cross-check.

        Applies the zero-vector rule for ``transform_geometry`` so that a
        default zero vector is rejected before the gateway call.
        """
        vector = validate_finite_vector3(request.vector, label="vector", allow_zero=True)
        if expected_op == "transform_geometry" and all(v == 0.0 for v in vector):
            raise ValueError("transform_geometry requires a non-zero scale/translation vector")
        origin_type = str(request.origin_type).strip().upper()
        if origin_type not in ALLOWED_ORIGIN_TYPES:
            raise ValueError(f"Unsupported origin_type: {request.origin_type}")
        axis = str(request.axis).strip().upper()
        if axis not in ALLOWED_SYMMETRIZE_AXES:
            raise ValueError(f"Unsupported symmetrize axis: {request.axis}")
        return vector, origin_type, axis
