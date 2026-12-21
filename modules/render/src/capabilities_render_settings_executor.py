"""Capability: Render settings configuration executor.

FR-RND-005: Configure render settings.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPythonCodeExecutorProtocol,
    IRenderSettingsProtocol,
)
from modules.render.src.taxonomy_render_constant import (
    DEFAULT_CYCLES_PRESET,
    MAX_QUALITY,
    MAX_RESOLUTION,
    MAX_RESOLUTION_PERCENTAGE,
    MIN_QUALITY,
    MIN_RESOLUTION,
    MIN_RESOLUTION_PERCENTAGE,
    VALID_CYCLES_PRESETS,
    VALID_FFMPEG_FORMATS,
    VALID_RENDER_SETTINGS_ENGINES,
    VALID_SETTINGS_FILE_FORMATS,
)
from modules.render.src.taxonomy_render_error import (
    RenderError,
    RenderErrorCategory,
)
from modules.render.src.taxonomy_render_event import RenderSettingsConfiguredEvent
from modules.render.src.taxonomy_render_vo import RenderSettingsVO
from modules.render.src.utility_render_code_builder import build_render_settings_code
from modules.render.src.utility_render_result_parser import parse_render_settings_result
from modules.shared.src.taxonomy_core_vo import (
    ImageFormat,
    Prompt,
    PythonCode,
    RenderEngine,
    SuccessFlag,
)

logger = logging.getLogger("BlenderMCPServer")


class RenderSettingsExecutor(IRenderSettingsProtocol):
    """Capability for FR-RND-005: render settings configuration."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_render_settings(self, request: RenderSettingsVO) -> RenderSettingsVO:
        """Configure scene render engine and output parameters."""
        normalized = await self._normalize(request)

        validation_error = await self._validate(normalized)
        if validation_error is not None:
            return await self._failure(normalized, validation_error.to_prompt())

        try:
            code = build_render_settings_code(normalized)
            raw = await self._execute_blender_code(code)
            metrics = parse_render_settings_result(raw)

            msg_text = "Render settings configured"
            if normalized.preset_normalized:
                valid_presets = ", ".join(sorted(VALID_CYCLES_PRESETS))
                msg_text = (
                    f"Render settings configured (warning: invalid cycles_preset normalized to "
                    f"'{DEFAULT_CYCLES_PRESET}'; valid: {valid_presets})"
                )
            msg = Prompt(msg_text)

            event = RenderSettingsConfiguredEvent(
                correlation_id=normalized.correlation_id,
                success=SuccessFlag(True),
                applied_resolution_x=metrics.applied_resolution_x,
                applied_resolution_y=metrics.applied_resolution_y,
                applied_format=metrics.applied_format,
                preset_normalized=normalized.preset_normalized,
                message=msg,
            )

            if self._event_emitter is not None:
                try:
                    await self._event_emitter.emit(event)
                except Exception:
                    logger.warning("Failed to emit RenderSettingsConfiguredEvent")

            logger.info("render_settings_configured event=%s", event)

            return replace(
                normalized,
                success=SuccessFlag(True),
                applied_resolution_x=metrics.applied_resolution_x,
                applied_resolution_y=metrics.applied_resolution_y,
                applied_format=metrics.applied_format,
                message=msg,
            )

        except Exception:
            logger.exception("Render settings configuration failed")
            return await self._failure(
                normalized,
                Prompt(f"[{RenderErrorCategory.EXECUTION.value}] Render settings configuration failed"),
            )

    # ─── Block 3: Module Helpers ───
    async def _normalize(self, request: RenderSettingsVO) -> RenderSettingsVO:
        engine = RenderEngine(str(request.engine).upper())
        file_format = ImageFormat(str(request.file_format).upper())
        ffmpeg_format = request.ffmpeg_format.upper() if request.ffmpeg_format is not None else None
        cycles_preset = request.cycles_preset
        preset_normalized = request.preset_normalized
        if cycles_preset is not None and cycles_preset not in VALID_CYCLES_PRESETS:
            cycles_preset = DEFAULT_CYCLES_PRESET
            preset_normalized = True
        return replace(
            request,
            engine=engine,
            file_format=file_format,
            ffmpeg_format=ffmpeg_format,
            cycles_preset=cycles_preset,
            preset_normalized=preset_normalized,
        )

    async def _validate(self, request: RenderSettingsVO) -> RenderError | None:
        if str(request.engine) not in VALID_RENDER_SETTINGS_ENGINES:
            valid = ", ".join(sorted(VALID_RENDER_SETTINGS_ENGINES))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported render engine: {request.engine}. Valid: {valid}"),
            )

        rx, ry = int(request.resolution_x), int(request.resolution_y)
        if not (MIN_RESOLUTION <= rx <= MAX_RESOLUTION) or not (MIN_RESOLUTION <= ry <= MAX_RESOLUTION):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Resolution must be between {MIN_RESOLUTION} and {MAX_RESOLUTION}"),
            )

        if not (MIN_RESOLUTION_PERCENTAGE <= int(request.resolution_percentage) <= MAX_RESOLUTION_PERCENTAGE):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(
                    f"resolution_percentage must be between {MIN_RESOLUTION_PERCENTAGE} and {MAX_RESOLUTION_PERCENTAGE}"
                ),
            )

        if str(request.file_format) not in VALID_SETTINGS_FILE_FORMATS:
            valid = ", ".join(sorted(VALID_SETTINGS_FILE_FORMATS))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported file_format: {request.file_format}. Valid: {valid}"),
            )

        if not (MIN_QUALITY <= int(request.quality) <= MAX_QUALITY):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"quality must be between {MIN_QUALITY} and {MAX_QUALITY}"),
            )

        if (request.ffmpeg_video_codec is not None or request.ffmpeg_format is not None) and str(
            request.file_format
        ) != "FFMPEG":
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("ffmpeg_format and ffmpeg_video_codec require file_format='FFMPEG'"),
            )

        if str(request.file_format) == "FFMPEG" and request.ffmpeg_video_codec is None:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("ffmpeg_video_codec is required when file_format='FFMPEG'"),
            )

        if request.ffmpeg_format is not None and request.ffmpeg_format not in VALID_FFMPEG_FORMATS:
            valid = ", ".join(sorted(VALID_FFMPEG_FORMATS))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported ffmpeg_format: {request.ffmpeg_format}. Valid: {valid}"),
            )

        return None

    async def _execute_blender_code(self, code: PythonCode) -> Prompt:
        return await self._code_executor.execute_python(code)

    async def _failure(self, request: RenderSettingsVO, message: Prompt) -> RenderSettingsVO:
        return replace(
            request,
            success=SuccessFlag(False),
            error_summary=str(message),
            message=message,
        )

    def __repr__(self) -> str:
        return "RenderSettingsExecutor()"
