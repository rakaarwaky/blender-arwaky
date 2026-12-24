"""Capability: Object transform executor (FR-Modeling-007)."""

from __future__ import annotations

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingObjectTransformProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, ObjectTransformRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_object_transform_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_object_transform_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingObjectTransformExecutor(IModelingObjectTransformProtocol):
    """Capability for FR-Modeling-007: object-level transform set and apply."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def set_object_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        """Set object-level location, rotation, and scale."""
        object_name, location, rotation, scale = validate_object_transform_request(
            request, expect_operation="set_object_transform"
        )
        code = build_object_transform_code(
            object_name=object_name,
            operation="set_object_transform",
            location=location,
            rotation=rotation,
            scale=scale,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return self._to_mutation(data, "set_object_transform", object_name)

    async def apply_transform(self, request: ObjectTransformRequestVO) -> ModelingMutationVO:
        """Apply object-level transforms to mesh data."""
        object_name, _location, _rotation, _scale = validate_object_transform_request(
            request, expect_operation="apply_transform"
        )
        code = build_object_transform_code(
            object_name=object_name,
            operation="apply_transform",
            apply_location=request.apply_location,
            apply_rotation=request.apply_rotation,
            apply_scale=request.apply_scale,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return self._to_mutation(data, "apply_transform", object_name)

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    @staticmethod
    def _to_mutation(
        data: dict[str, object],
        operation: str,
        object_name: str,
    ) -> ModelingMutationVO:
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Object transform {operation} completed")),
        )
