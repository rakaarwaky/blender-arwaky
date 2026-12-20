"""VSE strip and channel capability executor (FR-Vse-001)."""

from __future__ import annotations

from typing import Any

from .contract_vse_protocol import IVseStripProtocol
from .taxonomy_vse_vo import SequenceMutationVO, SequenceStateVO, SequenceStripVO
from .utility_vse_code_builder import (
    ALLOWED_STRIP_TYPES,
    build_configure_channel_code,
    build_create_strip_code,
    build_inspect_code,
    build_remove_strip_code,
    execute_gateway_code,
    parse_mutation_result,
    validate_channel,
    validate_frame,
    validate_limit,
    validate_strip_name,
)


class VseStripExecutor(IVseStripProtocol):
    """Inspect, create, rename, lock, mute, and remove VSE strips and channels."""

    def __init__(self, code_executor: Any) -> None:
        self._code_executor = code_executor

    async def inspect(self, limit: int = 100) -> SequenceStateVO:
        limit = validate_limit(limit)
        result = await execute_gateway_code(self._code_executor, build_inspect_code(limit))
        return SequenceStateVO(
            sequence_present=bool(result.get("sequence_present", False)),
            strips=tuple(
                SequenceStripVO(
                    name=str(strip.get("name", "")),
                    strip_type=str(strip.get("strip_type", "")),
                    channel=int(strip.get("channel", 0)),
                    frame_start=int(strip.get("frame_start", 0)),
                    frame_final=int(strip.get("frame_final", 0)),
                    filepath=str(strip["filepath"]) if strip.get("filepath") else None,
                )
                for strip in result.get("strips", [])
                if isinstance(strip, dict)
            ),
        )

    async def create_strip(
        self,
        strip_type: str,
        strip_name: str,
        filepath: str | None,
        channel: int,
        frame_start: int,
        frame_end: int | None = None,
        *,
        scene_name: str | None = None,
        mask_name: str | None = None,
    ) -> SequenceMutationVO:
        strip_type = str(strip_type).upper()
        if strip_type not in ALLOWED_STRIP_TYPES:
            raise ValueError(f"Unsupported sequence strip type: {strip_type}")
        name = validate_strip_name(strip_name)
        channel = validate_channel(channel)
        start = validate_frame(frame_start)
        end = start + 1 if frame_end is None else validate_frame(frame_end)
        if end <= start:
            raise ValueError("frame_end must be greater than frame_start")
        if strip_type != "COLOR" and not filepath:
            raise ValueError("filepath is required for media strips")
        result = await execute_gateway_code(
            self._code_executor,
            build_create_strip_code(strip_type, name, filepath, channel, start, end, scene_name, mask_name),
        )
        return parse_mutation_result(
            result,
            default_strip_name=name,
            default_strip_type=strip_type,
            default_message="Sequence strip created",
        )

    async def remove_strip(self, strip_name: str) -> SequenceMutationVO:
        name = validate_strip_name(strip_name)
        result = await execute_gateway_code(self._code_executor, build_remove_strip_code(name))
        return parse_mutation_result(result, default_strip_name=name, default_message="Sequence strip removed")

    async def configure_channel(
        self,
        channel: int,
        *,
        channel_name: str | None = None,
        lock: bool | None = None,
        mute: bool | None = None,
        strip_name: str | None = None,
    ) -> SequenceMutationVO:
        channel = validate_channel(channel)
        result = await execute_gateway_code(
            self._code_executor,
            build_configure_channel_code(channel, channel_name, lock, mute, strip_name),
        )
        return parse_mutation_result(result, default_strip_name=strip_name, default_message="Channel configured")
