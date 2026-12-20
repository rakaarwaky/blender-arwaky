"""Capability: Mesh inspection executor (FR-Modeling-001)."""

from __future__ import annotations

from typing import Any

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.modeling.src.contract_modeling_protocol import IModelingInspectionProtocol
from modules.modeling.src.taxonomy_modeling_vo import MeshInspectionRequestVO, MeshInspectionVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_inspection_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import (
    validate_inspection_limit,
    validate_object_name,
)


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingInspectionExecutor(IModelingInspectionProtocol):
    """Capability for FR-Modeling-001: mesh topology inspection and validation."""

    def __init__(self, code_executor: ICodeExecutionProtocol) -> None:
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
        object_name = validate_object_name(str(request.object_name))
        limit = validate_inspection_limit(request.limit)
        code = build_mesh_inspection_code(object_name=object_name, limit=limit, validate=validate)
        data = await self._execute(code)
        bmin = tuple(float(v) for v in data.get("bounds_min", (0.0, 0.0, 0.0)))
        bmax = tuple(float(v) for v in data.get("bounds_max", (0.0, 0.0, 0.0)))
        issues = tuple(str(item) for item in data.get("issues", ()))
        return MeshInspectionVO(
            object_name=str(data.get("object_name", object_name)),
            vertex_count=int(data.get("vertex_count", 0)),
            edge_count=int(data.get("edge_count", 0)),
            polygon_count=int(data.get("polygon_count", 0)),
            triangle_count=int(data.get("triangle_count", 0)),
            bounds_min=(bmin[0], bmin[1], bmin[2]) if len(bmin) == 3 else (0.0, 0.0, 0.0),
            bounds_max=(bmax[0], bmax[1], bmax[2]) if len(bmax) == 3 else (0.0, 0.0, 0.0),
            manifold_edge_count=int(data.get("manifold_edge_count", 0)),
            non_manifold_edge_count=int(data.get("non_manifold_edge_count", 0)),
            valid=bool(data.get("valid", True)),
            issues=issues,
            message=str(data.get("message", "Mesh inspection completed")),
        )

    async def _execute(self, code: str) -> dict[str, Any]:
        try:
            raw = await self._code_executor.execute_blender_code(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Gateway execution failed: {exc}") from exc
        return parse_gateway_result(raw)
