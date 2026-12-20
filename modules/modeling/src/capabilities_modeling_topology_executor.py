"""Capability: Topology editing executor (FR-Modeling-003)."""

from __future__ import annotations

from typing import Any

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.modeling.src.contract_modeling_protocol import IModelingTopologyProtocol
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, TopologyEditRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_topology_edit_code,
    parse_gateway_result,
)
from modules.modeling.src.utility_modeling_validation import validate_topology_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingTopologyExecutor(IModelingTopologyProtocol):
    """Capability for FR-Modeling-003: bounded mesh topology editing."""

    def __init__(self, code_executor: ICodeExecutionProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def extrude(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Extrude selected mesh elements."""
        return await self._run_topology_op(request, expected_op="extrude")

    async def inset(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Inset selected faces."""
        return await self._run_topology_op(request, expected_op="inset")

    async def bevel(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Bevel selected edges or vertices."""
        return await self._run_topology_op(request, expected_op="bevel")

    async def subdivide(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Subdivide selected mesh elements."""
        return await self._run_topology_op(request, expected_op="subdivide")

    async def bridge_loops(self, request: TopologyEditRequestVO) -> ModelingMutationVO:
        """Bridge selected edge loops."""
        return await self._run_topology_op(request, expected_op="bridge_loops")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_topology_op(self, request: TopologyEditRequestVO, expected_op: str) -> ModelingMutationVO:
        effective = (
            request
            if request.operation
            else TopologyEditRequestVO(
                object_name=request.object_name,
                operation=expected_op,
                selection_indices=request.selection_indices,
                offset=request.offset,
                cuts=request.cuts,
                segments=request.segments,
            )
        )
        object_name, operation, indices, offset, cuts, segments = validate_topology_request(effective)
        if operation != expected_op:
            raise ValueError(f"Expected operation '{expected_op}', got '{operation}'")
        code = build_topology_edit_code(
            object_name=object_name,
            operation=operation,
            selection_indices=indices,
            offset=offset,
            cuts=cuts,
            segments=segments,
        )
        data = await self._execute(code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", operation)),
            changed=bool(data.get("changed", True)),
            vertex_count=int(data["vertex_count"]) if data.get("vertex_count") is not None else None,
            face_count=int(data["face_count"]) if data.get("face_count") is not None else None,
            message=str(data.get("message", f"Topology {operation} completed")),
        )

    async def _execute(self, code: str) -> dict[str, Any]:
        try:
            raw = await self._code_executor.execute_blender_code(code)
        except ValueError:
            raise
        except Exception as exc:
            raise RuntimeError(f"Gateway execution failed: {exc}") from exc
        return parse_gateway_result(raw)
