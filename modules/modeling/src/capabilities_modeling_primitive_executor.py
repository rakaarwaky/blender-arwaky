"""Capability: Primitive creation executor (FR-Modeling-002)."""

from __future__ import annotations

from typing import Any

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.modeling.src.contract_modeling_protocol import IModelingPrimitiveProtocol
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, PrimitiveCreationRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_primitive_creation_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import validate_primitive_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingPrimitiveExecutor(IModelingPrimitiveProtocol):
    """Capability for FR-Modeling-002: bounded mesh and scene primitive creation."""

    def __init__(self, code_executor: ICodeExecutionProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def create_primitive(self, request: PrimitiveCreationRequestVO) -> ModelingMutationVO:
        """Create a validated mesh or scene primitive in Blender."""
        primitive_type, size, segments, location = validate_primitive_request(request)
        name = str(request.name).strip()
        code = build_primitive_creation_code(
            primitive_type=primitive_type,
            name=name,
            location=location,
            size=size,
            segments=segments,
        )
        data = await self._execute(code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", name or primitive_type.title())),
            operation=str(data.get("operation", "create_primitive")),
            changed=bool(data.get("changed", True)),
            vertex_count=int(data["vertex_count"]) if data.get("vertex_count") is not None else None,
            face_count=int(data["face_count"]) if data.get("face_count") is not None else None,
            message=str(data.get("message", f"Primitive {primitive_type} created")),
        )

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _execute(self, code: str) -> dict[str, Any]:
        try:
            raw = await self._code_executor.execute_blender_code(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Gateway execution failed: {exc}") from exc
        return parse_gateway_result(raw)
