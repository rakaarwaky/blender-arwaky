"""Capability: UV layout executor (FR-Modeling-009)."""

from __future__ import annotations

from dataclasses import replace

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingUvLayoutProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, UvLayoutRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_uv_layout_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_uv_layout_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingUvLayoutExecutor(IModelingUvLayoutProtocol):
    """Capability for FR-Modeling-009: bounded UV unwrap, pack, and layer creation."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def unwrap_uv(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Unwrap or project UV coordinates on a bounded method set."""
        effective = request if request.method else replace(request, method="UNWRAP")
        object_name, method, uv_layer_name, angle_limit, island_margin = validate_uv_layout_request(effective)
        code = build_uv_layout_code(
            object_name=object_name,
            method=method,
            uv_layer_name=uv_layer_name,
            angle_limit=angle_limit,
            island_margin=island_margin,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", method.lower())),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"UV {method.lower()} completed")),
        )

    async def pack_uv_islands(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Pack UV islands with bounded margin."""
        return await self._run_uv(request, expected_method="PACK_ISLANDS")

    async def create_uv_layer(self, request: UvLayoutRequestVO) -> ModelingMutationVO:
        """Create or ensure a named UV map layer on a mesh."""
        return await self._run_uv(request, expected_method="CREATE_LAYER")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_uv(self, request: UvLayoutRequestVO, expected_method: str) -> ModelingMutationVO:
        effective = request if request.method else replace(request, method=expected_method)
        object_name, method, uv_layer_name, angle_limit, island_margin = validate_uv_layout_request(effective)
        if method != expected_method:
            raise ValueError(f"Expected method '{expected_method}', got '{method}'")
        code = build_uv_layout_code(
            object_name=object_name,
            method=method,
            uv_layer_name=uv_layer_name,
            angle_limit=angle_limit,
            island_margin=island_margin,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", method.lower())),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"UV {method.lower()} completed")),
        )
