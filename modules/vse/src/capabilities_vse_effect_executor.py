"""VSE effect and modifier capability executor (FR-Vse-003)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from .contract_vse_protocol import IVseEffectProtocol
from .taxonomy_vse_constant import (
    ALLOWED_EFFECTS,
    ALLOWED_FADE_TYPES,
    ALLOWED_MODIFIER_ACTIONS,
    ALLOWED_MODIFIERS,
    TRANSITION_EFFECTS,
)
from .taxonomy_vse_vo import SequenceMutationVO, VseEffectRequestVO
from .utility_vse_code_builder import (
    build_add_effect_strip_code,
    build_apply_fades_code,
    build_strip_modifier_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_channel,
    validate_frame,
    validate_strip_name,
)


# ─── Block 1: Module Declaration ───
class VseEffectExecutor(IVseEffectProtocol):
    """Attach and configure VSE transition/effect strips, modifiers, and fades."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def add_effect_strip(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        effect_type = str(request.effect_type or "").upper()
        if effect_type not in ALLOWED_EFFECTS:
            raise ValueError(f"Unsupported effect strip type: {effect_type}")
        for name in request.target_strips:
            validate_strip_name(name, label="target_strips")
        if effect_type in TRANSITION_EFFECTS and len(request.target_strips) < 2:
            raise ValueError(f"Transition effect {effect_type} requires two input strips")
        validate_channel(request.channel)
        start = validate_frame(request.frame_start) if request.frame_start is not None else None
        end = validate_frame(request.frame_end) if request.frame_end is not None else None
        if start is not None and end is not None and end <= start:
            raise ValueError("frame_end must be greater than frame_start")
        normalized = replace(request, effect_type=effect_type)
        result = await execute_gateway_code(self._code_executor, build_add_effect_strip_code(normalized))
        return parse_mutation_result(result, default_strip_type=effect_type, default_message="Effect strip added")

    async def configure_strip_modifier(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        if not request.target_strips:
            raise ValueError("target_strips is required for strip modifier")
        for name in request.target_strips:
            validate_strip_name(name, label="target_strips")
        action = str(request.modifier_action or "add").lower()
        if action not in ALLOWED_MODIFIER_ACTIONS:
            raise ValueError(f"Unsupported modifier action: {action}")
        mod_type = str(request.modifier_type or "").upper() if request.modifier_type is not None else None
        if action == "add":
            if not mod_type or mod_type not in ALLOWED_MODIFIERS:
                raise ValueError(f"Unsupported strip modifier type: {mod_type or ''}")
        elif action in {"remove", "reorder", "configure"}:
            if not request.modifier_name or not str(request.modifier_name).strip():
                raise ValueError(f"modifier_name is required for modifier action: {action}")
            if action == "reorder":
                direction = str(request.parameters.get("direction", "UP")).upper()
                if direction not in {"UP", "DOWN"}:
                    raise ValueError("reorder direction must be UP or DOWN")
            elif action == "configure" and not request.parameters:
                raise ValueError("parameters are required for modifier configure action")
        normalized = replace(request, modifier_action=action, modifier_type=mod_type)
        result = await execute_gateway_code(self._code_executor, build_strip_modifier_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=request.target_strips[0],
            default_message=f"Strip modifier {action} completed",
        )

    async def apply_fades(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        if not request.target_strips:
            raise ValueError("target_strips is required for fades")
        for name in request.target_strips:
            validate_strip_name(name, label="target_strips")
        fade_type = str(request.fade_type or "IN_OUT").upper()
        if fade_type not in ALLOWED_FADE_TYPES:
            raise ValueError(f"Unsupported fade type: {fade_type}")
        if not 1 <= int(request.fade_duration) <= 10000:
            raise ValueError("fade_duration must be between 1 and 10000 frames")
        normalized = replace(request, fade_type=fade_type)
        result = await execute_gateway_code(self._code_executor, build_apply_fades_code(normalized))
        return parse_mutation_result(
            result,
            default_strip_name=request.target_strips[0],
            default_message="Fades applied",
        )


# ─── Block 3: Module Helpers ───
