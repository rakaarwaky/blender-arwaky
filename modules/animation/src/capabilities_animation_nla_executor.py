"""Native Blender 5.2 NLA track and strip capability executor (FR-Animation-004)."""

from __future__ import annotations

import json
from collections.abc import Mapping

from modules.animation.src.contract_animation_protocol import INlaTrackStripProtocol
from modules.animation.src.taxonomy_animation_constant import (
    ALLOWED_NLA_BLEND_TYPES,
    ALLOWED_NLA_EXTRAPOLATIONS,
    MAX_FRAME,
    MAX_NAME_LENGTH,
    MAX_NLA_BLEND,
    MAX_NLA_INFLUENCE,
    MAX_NLA_REPEAT,
    MAX_NLA_SCALE,
    MIN_FRAME,
    MIN_NLA_BLEND,
    MIN_NLA_INFLUENCE,
    MIN_NLA_REPEAT,
    MIN_NLA_SCALE,
)
from modules.animation.src.taxonomy_animation_vo import NlaMutationVO, NlaStripVO, NlaTrackVO
from modules.animation.src.utility_animation_code_builder import (
    build_add_nla_strip_code,
    build_create_nla_track_code,
    build_remove_nla_strip_code,
    build_set_nla_strip_code,
)


# ─── Block 1: Module Declaration ───
class AnimationNlaExecutor(INlaTrackStripProtocol):
    """Execute bounded native NLA track and strip actions."""

    def __init__(self, code_executor: object) -> None:
        self._code_executor = code_executor

    # ─── Block 2: Module Contract ───
    async def create_nla_track(
        self, armature_name: str, track_name: str, is_solo: bool = False, is_muted: bool = False
    ) -> NlaTrackVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        code = build_create_nla_track_code(armature_name, track_name, is_solo, is_muted)
        result = await self._execute(code)
        return NlaTrackVO(
            armature_name=str(result.get("armature_name", armature_name)),
            track_name=str(result.get("track_name", track_name)),
            strip_count=int(result.get("strip_count", 0)),
            is_solo=bool(result.get("is_solo", is_solo)),
            is_muted=bool(result.get("is_muted", is_muted)),
            changed=bool(result.get("changed", True)),
        )

    async def add_nla_strip(
        self,
        armature_name: str,
        track_name: str,
        action_name: str,
        strip_name: str,
        frame_start: float,
        scale: float = 1.0,
        repeat: float = 1.0,
        blend_in: float = 0.0,
        blend_out: float = 0.0,
        influence: float = 1.0,
        blend_type: str = "REPLACE",
        extrapolation: str = "HOLD",
        reverse: bool = False,
    ) -> NlaStripVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        action_name = await self._bounded_name(action_name, "action_name")
        strip_name = await self._bounded_name(strip_name, "strip_name")
        bounded_frame = int(await self._bounded_float(frame_start, "frame_start", float(MIN_FRAME), float(MAX_FRAME)))
        scale = await self._bounded_float(scale, "scale", MIN_NLA_SCALE, MAX_NLA_SCALE)
        repeat = await self._bounded_float(repeat, "repeat", MIN_NLA_REPEAT, MAX_NLA_REPEAT)
        blend_in = await self._bounded_float(blend_in, "blend_in", MIN_NLA_BLEND, MAX_NLA_BLEND)
        blend_out = await self._bounded_float(blend_out, "blend_out", MIN_NLA_BLEND, MAX_NLA_BLEND)
        influence = await self._bounded_float(influence, "influence", MIN_NLA_INFLUENCE, MAX_NLA_INFLUENCE)
        if blend_type not in ALLOWED_NLA_BLEND_TYPES:
            raise ValueError("unsupported NLA blend_type")
        if extrapolation not in ALLOWED_NLA_EXTRAPOLATIONS:
            raise ValueError("unsupported NLA extrapolation")
        code = build_add_nla_strip_code(
            armature_name,
            track_name,
            action_name,
            strip_name,
            bounded_frame,
            scale,
            repeat,
            blend_in,
            blend_out,
            influence,
            blend_type,
            extrapolation,
            reverse,
        )
        result = await self._execute(code)
        return await self._strip_from_result(
            result,
            {
                "armature_name": armature_name,
                "track_name": track_name,
                "strip_name": strip_name,
                "action_name": action_name,
            },
        )

    async def set_nla_strip(
        self,
        armature_name: str,
        track_name: str,
        strip_name: str,
        frame_start: float | None = None,
        scale: float | None = None,
        repeat: float | None = None,
        blend_in: float | None = None,
        blend_out: float | None = None,
        influence: float | None = None,
        blend_type: str | None = None,
        extrapolation: str | None = None,
        reverse: bool | None = None,
    ) -> NlaStripVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        strip_name = await self._bounded_name(strip_name, "strip_name")
        if all(
            value is None
            for value in (
                frame_start,
                scale,
                repeat,
                blend_in,
                blend_out,
                influence,
                blend_type,
                extrapolation,
                reverse,
            )
        ):
            raise ValueError("at least one NLA strip property must be provided")
        assignments = await self._build_strip_assignments(
            frame_start, scale, repeat, blend_in, blend_out, influence, blend_type, extrapolation, reverse
        )
        code = build_set_nla_strip_code(armature_name, track_name, strip_name, assignments)
        result = await self._execute(code)
        return await self._strip_from_result(
            result, {"armature_name": armature_name, "track_name": track_name, "strip_name": strip_name}
        )

    async def remove_nla_strip(self, armature_name: str, track_name: str, strip_name: str) -> NlaMutationVO:
        armature_name = await self._bounded_name(armature_name, "armature_name")
        track_name = await self._bounded_name(track_name, "track_name")
        strip_name = await self._bounded_name(strip_name, "strip_name")
        code = build_remove_nla_strip_code(armature_name, track_name, strip_name)
        result = await self._execute(code)
        return NlaMutationVO(
            armature_name=str(result.get("armature_name", armature_name)),
            track_name=str(result.get("track_name", track_name)),
            strip_name=str(result.get("strip_name", strip_name)),
            changed=bool(result.get("changed", True)),
            removed=bool(result.get("removed", True)),
        )

    # ─── Block 3: Module Helpers ───
    async def _build_strip_assignments(
        self,
        frame_start: float | None,
        scale: float | None,
        repeat: float | None,
        blend_in: float | None,
        blend_out: float | None,
        influence: float | None,
        blend_type: str | None,
        extrapolation: str | None,
        reverse: bool | None,
    ) -> list[str]:
        assignments: list[str] = []
        bounds = {
            "frame_start": (float(MIN_FRAME), float(MAX_FRAME)),
            "scale": (MIN_NLA_SCALE, MAX_NLA_SCALE),
            "repeat": (MIN_NLA_REPEAT, MAX_NLA_REPEAT),
            "blend_in": (MIN_NLA_BLEND, MAX_NLA_BLEND),
            "blend_out": (MIN_NLA_BLEND, MAX_NLA_BLEND),
            "influence": (MIN_NLA_INFLUENCE, MAX_NLA_INFLUENCE),
        }
        values = {
            "frame_start": frame_start,
            "scale": scale,
            "repeat": repeat,
            "blend_in": blend_in,
            "blend_out": blend_out,
            "influence": influence,
        }
        for prop_name, value in values.items():
            if value is not None:
                minimum, maximum = bounds[prop_name]
                number = await self._bounded_float(value, prop_name, minimum, maximum)
                assignments.append(f"strip.{prop_name} = {number}")
        if blend_type is not None:
            if blend_type not in ALLOWED_NLA_BLEND_TYPES:
                raise ValueError("unsupported NLA blend_type")
            assignments.append(f"strip.blend_type = {json.dumps(blend_type)}")
        if extrapolation is not None:
            if extrapolation not in ALLOWED_NLA_EXTRAPOLATIONS:
                raise ValueError("unsupported NLA extrapolation")
            assignments.append(f"strip.extrapolation = {json.dumps(extrapolation)}")
        if reverse is not None:
            assignments.append(f"strip.use_reverse = {bool(reverse)}")
        return assignments

    async def _execute(self, code: str) -> Mapping[str, object]:
        result = await self._code_executor.execute_blender_code(code)
        if not isinstance(result, Mapping):
            raise RuntimeError("Gateway returned a non-object NLA result")
        return result

    @staticmethod
    async def _bounded_name(value: str, label: str) -> str:
        name = str(value).strip()
        if not name or len(name) > MAX_NAME_LENGTH:
            raise ValueError(f"{label} must be 1-256 characters")
        return name

    @staticmethod
    async def _bounded_float(value: float, label: str, minimum: float, maximum: float) -> float:
        number = float(value)
        if not minimum <= number <= maximum:
            raise ValueError(f"{label} must be between {minimum} and {maximum}")
        return number

    @staticmethod
    async def _strip_from_result(result: Mapping[str, object], fallback: Mapping[str, object]) -> NlaStripVO:
        return NlaStripVO(
            armature_name=str(result.get("armature_name", fallback.get("armature_name", ""))),
            track_name=str(result.get("track_name", fallback.get("track_name", ""))),
            strip_name=str(result.get("strip_name", fallback.get("strip_name", ""))),
            action_name=str(result.get("action_name", fallback.get("action_name", ""))),
            frame_start=float(result.get("frame_start", 0.0)),
            frame_end=float(result.get("frame_end", 0.0)),
            scale=float(result.get("scale", 1.0)),
            repeat=float(result.get("repeat", 1.0)),
            blend_in=float(result.get("blend_in", 0.0)),
            blend_out=float(result.get("blend_out", 0.0)),
            influence=float(result.get("influence", 1.0)),
            blend_type=str(result.get("blend_type", "REPLACE")),
            extrapolation=str(result.get("extrapolation", "HOLD")),
            reversed=bool(result.get("reversed", False)),
            changed=bool(result.get("changed", True)),
        )
