"""Capability: Vertex attribute executor (FR-Modeling-010)."""

from __future__ import annotations

from dataclasses import replace

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingVertexAttributeProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, VertexAttributeRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_vertex_attribute_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_vertex_attribute_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingVertexAttributeExecutor(IModelingVertexAttributeProtocol):
    """Capability for FR-Modeling-010: vertex groups, weights, and mesh attributes."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def create_vertex_group(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Create a vertex group on a mesh object."""
        return await self._run_vertex_attribute(request, expected_operation="create_vertex_group")

    async def assign_vertex_weights(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Assign bounded weights to vertex indices in a vertex group."""
        return await self._run_vertex_attribute(request, expected_operation="assign_vertex_weights")

    async def create_attribute(self, request: VertexAttributeRequestVO) -> ModelingMutationVO:
        """Create a generic mesh attribute with validated domain and data type."""
        return await self._run_vertex_attribute(request, expected_operation="create_attribute")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_vertex_attribute(
        self, request: VertexAttributeRequestVO, expected_operation: str
    ) -> ModelingMutationVO:
        effective = request if request.operation else replace(request, operation=expected_operation)
        object_name, name, domain, data_type, indices, weight = validate_vertex_attribute_request(effective)
        code = build_vertex_attribute_code(
            object_name=object_name,
            operation=expected_operation,
            attribute_name=name,
            domain=domain,
            data_type=data_type,
            indices=indices,
            weight=weight,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", expected_operation)),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Vertex attribute {expected_operation} completed")),
        )
