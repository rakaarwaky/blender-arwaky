"""Capability: Modifier lifecycle executor (FR-Modeling-008)."""

from __future__ import annotations

from dataclasses import replace

from modules.modeling.src.contract_modeling_protocol import (
    IBlenderCodeExecutorProtocol,
    IModelingModifierProtocol,
)
from modules.modeling.src.taxonomy_modeling_vo import ModelingMutationVO, ModifierRequestVO
from modules.modeling.src.utility_modeling_code_builder import (
    build_modifier_code,
    execute_gateway_code,
    parse_optional_int,
)
from modules.modeling.src.utility_modeling_validation import validate_modifier_request


# ─── Block 1: Module Declaration ────────────────────────────────────────────
class ModelingModifierExecutor(IModelingModifierProtocol):
    """Capability for FR-Modeling-008: bounded non-destructive modifier lifecycle."""

    def __init__(self, code_executor: IBlenderCodeExecutorProtocol) -> None:
        if code_executor is None:
            raise ValueError("code_executor must be provided")
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ────────────────────────────────────────────
    async def add_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Add a bounded modifier to an object."""
        return await self._run_modifier(request, expected_action="add")

    async def configure_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Configure parameters on an existing modifier."""
        return await self._run_modifier(request, expected_action="configure")

    async def apply_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Apply an existing modifier to mesh data."""
        return await self._run_modifier(request, expected_action="apply")

    async def remove_modifier(self, request: ModifierRequestVO) -> ModelingMutationVO:
        """Remove an existing modifier from an object."""
        return await self._run_modifier(request, expected_action="remove")

    # ─── Block 3: Module Helpers ─────────────────────────────────────────────
    async def _run_modifier(self, request: ModifierRequestVO, expected_action: str) -> ModelingMutationVO:
        effective = request if request.action else replace(request, action=expected_action)
        object_name, action, modifier_name, modifier_type, parameters = validate_modifier_request(effective)
        if action != expected_action:
            raise ValueError(f"Expected action '{expected_action}', got '{action}'")
        code = build_modifier_code(
            object_name=object_name,
            action=action,
            modifier_name=modifier_name,
            modifier_type=modifier_type,
            parameters=parameters,
        )
        data = await execute_gateway_code(self._code_executor, code)
        return ModelingMutationVO(
            object_name=str(data.get("object_name", object_name)),
            operation=str(data.get("operation", action)),
            changed=bool(data.get("changed", True)),
            vertex_count=parse_optional_int(data, "vertex_count"),
            face_count=parse_optional_int(data, "face_count"),
            message=str(data.get("message", f"Modifier {action} completed")),
        )
