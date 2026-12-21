"""Capability: Mesh inspection executor (FR-Modeling-001)."""

from __future__ import annotations

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingInspectionProtocol,
)
from modules.modeling.src.taxonomy_modeling_error import ModelingError, ModelingErrorCategory
from modules.modeling.src.taxonomy_modeling_vo import MeshInspectionRequestVO, MeshInspectionVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_inspection_code,
    execute_gateway_code,
    parse_int,
    parse_vector3,
)
from modules.modeling.src.utility_modeling_validation import (
    validate_inspection_limit,
    validate_object_name,
)


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingInspectionExecutor(IModelingInspectionProtocol):
    """Capability for FR-Modeling-001: mesh topology inspection and validation."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def get_statistics(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        """Inspect mesh topology statistics and bounding box."""
        return await self._inspect(request, validate=False)

    async def validate_mesh(self, request: MeshInspectionRequestVO) -> MeshInspectionVO:
        """Inspect mesh statistics and run geometry validation."""
        return await self._inspect(request, validate=True)

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _inspect(self, request: MeshInspectionRequestVO, validate: bool) -> MeshInspectionVO:
        object_name = validate_object_name(request.object_name)
        limit = validate_inspection_limit(request.limit)
        code = build_mesh_inspection_code(object_name=object_name, limit=limit, validate=validate)
        data = await execute_gateway_code(self._code_executor, code)
        raw_issues = data.get("issues", ())
        if not isinstance(raw_issues, (list, tuple)):
            raise ModelingError(
                category=ModelingErrorCategory.GATEWAY_FAILURE,
                message=f"Malformed gateway payload: 'issues' must be a sequence, got {raw_issues!r}",
            )
        return MeshInspectionVO(
            object_name=str(data.get("object_name", object_name)),
            vertex_count=parse_int(data, "vertex_count"),
            edge_count=parse_int(data, "edge_count"),
            polygon_count=parse_int(data, "polygon_count"),
            triangle_count=parse_int(data, "triangle_count"),
            bounds_min=parse_vector3(data, "bounds_min"),
            bounds_max=parse_vector3(data, "bounds_max"),
            manifold_edge_count=parse_int(data, "manifold_edge_count"),
            non_manifold_edge_count=parse_int(data, "non_manifold_edge_count"),
            valid=bool(data.get("valid", True)),
            issues=tuple(str(item) for item in raw_issues),
            message=str(data.get("message", "Mesh inspection completed")),
        )
