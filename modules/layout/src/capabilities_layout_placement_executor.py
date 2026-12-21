"""Capability: Layout asset placement executor (FR-Layout-003)."""

from __future__ import annotations

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol

from .contract_layout_protocol import ILayoutPlacementProtocol
from .taxonomy_layout_event import AssetPlacedEvent
from .taxonomy_layout_vo import AssetPlacementRequestVO, LayoutMutationVO
from .utility_layout_code_builder import build_place_asset_code
from .utility_layout_executor_helper import emit_layout_event, execute_layout_code
from .utility_layout_result_parser import parse_layout_mutation


# ─── Block 1: Module Declaration ─────────────────────────────────────────────
class LayoutPlacementExecutor(ILayoutPlacementProtocol):
    """Capability executor for FR-Layout-003: asset placement."""

    def __init__(
        self,
        code_executor: ICodeExecutionProtocol,
        event_emitter: object | None = None,
    ) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def place_asset(self, request: AssetPlacementRequestVO) -> LayoutMutationVO:
        """Place an asset or linked duplicate into the scene."""
        code = build_place_asset_code(request)
        raw = await execute_layout_code(self._code_executor, code, "Asset placement")
        target = request.instance_name or request.asset_ref
        result = parse_layout_mutation(raw, target, "Asset placed")
        await emit_layout_event(self._event_emitter, AssetPlacedEvent(target_name=result.target_name))
        return result

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    def __repr__(self) -> str:
        return "LayoutPlacementExecutor()"
