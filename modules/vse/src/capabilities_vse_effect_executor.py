"""VSE effect and modifier capability executor (FR-Vse-003)."""

from __future__ import annotations

from typing import Any

from .contract_vse_protocol import IVseEffectProtocol
from .taxonomy_vse_vo import SequenceMutationVO, VseEffectRequestVO
from .utility_vse_code_builder import (
    build_add_effect_strip_code,
    build_apply_fades_code,
    build_strip_modifier_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_channel,
    validate_frame,
)

_ALLOWED_EFFECTS = {
    "CROSS",
    "GAMMA_CROSS",
    "WIPE",
    "TRANSFORM",
    "SPEED",
    "ADJUSTMENT",
    "GLOW",
    "GAUSSIAN_BLUR",
    "COLORMIX",
    "MULTICAM",
}
_TRANSITION_EFFECTS = {"CROSS", "GAMMA_CROSS", "WIPE"}
_ALLOWED_MODIFIERS = {
    "COLOR_BALANCE",
    "CURVES",
    "HUE_CORRECT",
    "BRIGHT_CONTRAST",
    "MASK",
    "WHITE_BALANCE",
    "TONEMAP",
    "SOUND_EQUALIZER",
    "COMPOSITOR",
}
_ALLOWED_MODIFIER_ACTIONS = {"add", "remove", "reorder", "duplicate", "configure"}
_ALLOWED_FADE_TYPES = {"IN", "OUT", "IN_OUT", "CROSSFADE_SOUNDS"}


class VseEffectExecutor(IVseEffectProtocol):
    """Attach and configure VSE transition/effect strips, modifiers, and fades."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def add_effect_strip(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        effect_type = str(request.effect_type or "").upper()
        if effect_type not in _ALLOWED_EFFECTS:
            raise ValueError(f"Unsupported effect strip type: {effect_type}")
        if effect_type in _TRANSITION_EFFECTS and len(request.target_strips) < 2:
            raise ValueError(f"Transition effect {effect_type} requires two input strips")
        validate_channel(request.channel)
        if request.frame_start is not None:
            validate_frame(request.frame_start)
        if request.frame_end is not None:
            validate_frame(request.frame_end)
        result = await execute_gateway_code(self._code_executor, build_add_effect_strip_code(request))
        return parse_mutation_result(result, default_strip_type=effect_type, default_message="Effect strip added")

    async def configure_strip_modifier(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        if not request.target_strips:
            raise ValueError("target_strips is required for strip modifier")
        action = str(request.modifier_action or "add").lower()
        if action not in _ALLOWED_MODIFIER_ACTIONS:
            raise ValueError(f"Unsupported modifier action: {action}")
        if action == "add":
            mod_type = str(request.modifier_type or "").upper()
            if mod_type not in _ALLOWED_MODIFIERS:
                raise ValueError(f"Unsupported strip modifier type: {mod_type}")
        result = await execute_gateway_code(self._code_executor, build_strip_modifier_code(request))
        return parse_mutation_result(
            result,
            default_strip_name=request.target_strips[0],
            default_message=f"Strip modifier {action} completed",
        )

    async def apply_fades(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        if not request.target_strips:
            raise ValueError("target_strips is required for fades")
        fade_type = str(request.fade_type or "IN_OUT").upper()
        if fade_type not in _ALLOWED_FADE_TYPES:
            raise ValueError(f"Unsupported fade type: {fade_type}")
        if not 1 <= int(request.fade_duration) <= 10000:
            raise ValueError("fade_duration must be between 1 and 10000 frames")
        result = await execute_gateway_code(self._code_executor, build_apply_fades_code(request))
        return parse_mutation_result(
            result,
            default_strip_name=request.target_strips[0],
            default_message="Fades applied",
        )
