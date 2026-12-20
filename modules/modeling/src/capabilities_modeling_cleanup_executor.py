"""Capability: Mesh cleanup executor (FR-Modeling-004)."""

from __future__ import annotations

from typing import Any

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.modeling.src.contract_modeling_protocol import IModelingCleanupProtocol
from modules.modeling.src.taxonomy_modeling_vo import MeshCleanupRequestVO, ModelingCleanupVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_mesh_cleanup_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import validate_cleanup_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingCleanupExecutor(IModelingCleanupProtocol):
    """Capability for FR-Modeling-004: bounded mesh cleanup operations."""

    def __init__(self, code_executor: ICodeExecutionProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def merge_by_distance(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Merge duplicate vertices within merge distance."""
        return await self._run_cleanup(request, expected_op="merge_by_distance")

    async def dissolve_degenerate(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Dissolve degenerate edges and faces."""
        return await self._run_cleanup(request, expected_op="dissolve_degenerate")

    async def fill_holes(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Fill holes in mesh geometry."""
        return await self._run_cleanup(request, expected_op="fill_holes")

    async def convert_tris_quads(self, request: MeshCleanupRequestVO) -> ModelingCleanupVO:
        """Convert triangles to quads or quads to triangles."""
        return await self._run_cleanup(request, expected_op="convert_tris_quads")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_cleanup(self, request: MeshCleanupRequestVO, expected_op: str) -> ModelingCleanupVO:
        effective = (
            request
            if request.operation
            else MeshCleanupRequestVO(
                object_name=request.object_name,
                operation=expected_op,
                merge_distance=request.merge_distance,
                sides=request.sides,
            )
        )
        object_name, operation, merge_distance, sides = validate_cleanup_request(effective)
        if operation != expected_op:
            raise ValueError(f"Expected operation '{expected_op}', got '{operation}'")
        code = build_mesh_cleanup_code(
            object_name=object_name,
            operation=operation,
            merge_distance=merge_distance,
            sides=sides,
        )
        data = await self._execute(code)
        return ModelingCleanupVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", False)),
            removed_vertices=int(data.get("removed_vertices", 0)),
            removed_faces=int(data.get("removed_faces", 0)),
            converted_faces=int(data.get("converted_faces", 0)),
            message=str(data.get("message", f"Mesh cleanup {operation} completed")),
        )

    async def _execute(self, code: str) -> dict[str, Any]:
        try:
            raw = await self._code_executor.execute_blender_code(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Gateway execution failed: {exc}") from exc
        return parse_gateway_result(raw)
