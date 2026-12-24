"""Capability: Primitive creation executor (FR-Modeling-002)."""

from __future__ import annotations

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingPrimitiveProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, PrimitiveCreationRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_primitive_creation_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_primitive_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingPrimitiveExecutor(IModelingPrimitiveProtocol):
    """Capability for FR-Modeling-002: bounded mesh and scene primitive creation."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def create_primitive(self, request: PrimitiveCreationRequestVO) -> ModelingMutationVO:
        """Create a validated mesh or scene primitive in Blender.

        Empty ``request.name`` is allowed and delegates naming to Blender.
        """
        primitive_type, size, segments, location = validate_primitive_request(request)
        name = str(request.name).strip()
        code = build_primitive_creation_code(
            primitive_type=primitive_type,
            name=name,
            location=location,
            size=size,
            segments=segments,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", name or primitive_type.title())),
            operation=str(data.get("operation", "create_primitive")),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Primitive {primitive_type} created")),
        )

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
