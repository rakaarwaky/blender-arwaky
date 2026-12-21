"""Capability: Render Freestyle configuration executor.

FR-RND-009: Configure Freestyle line-art output.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPythonCodeExecutorProtocol,
    IRenderFreestyleProtocol,
)
from modules.render.src.taxonomy_render_constant import (
    MAX_LINE_WIDTH,
    MAX_MODULE_VISIBILITY,
    MAX_STROKE_LENGTH,
    MIN_LINE_WIDTH,
    MIN_MODULE_VISIBILITY,
    MIN_STROKE_LENGTH,
    VALID_FREESTYLE_MODULES,
)
from modules.render.src.taxonomy_render_error import (
    RenderError,
    RenderErrorCategory,
)
from modules.render.src.taxonomy_render_event import FreestyleConfiguredEvent
from modules.render.src.taxonomy_render_vo import FreestyleVO
from modules.render.src.utility_render_code_builder import build_freestyle_code
from modules.render.src.utility_render_result_parser import parse_freestyle_result
from modules.shared.src.taxonomy_core_vo import (
    Prompt,
    PythonCode,
    SuccessFlag,
)

logger = logging.getLogger("BlenderMCPServer")


class RenderFreestyleExecutor(IRenderFreestyleProtocol):
    """Capability for FR-RND-009: Freestyle configuration."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_freestyle(self, request: FreestyleVO) -> FreestyleVO:
        """Configure Freestyle line-art output modules and line styles."""
        normalized = await self._normalize(request)
        validation_error = await self._validate(normalized)
        if validation_error is not None:
            return await self._failure(normalized, validation_error.to_prompt())

        try:
            code = build_freestyle_code(normalized)
            raw = await self._execute_blender_code(code)
            metrics = parse_freestyle_result(raw)

            if not metrics.view_layer_found:
                return await self._failure(
                    normalized,
                    Prompt(
                        f"[{RenderErrorCategory.SCENE_STATE.value}] View layer '{normalized.view_layer_name}' not found"
                    ),
                )

            event = FreestyleConfiguredEvent(
                correlation_id=normalized.correlation_id,
                success=SuccessFlag(True),
                applied_modules=metrics.applied_modules,
                message=Prompt("Freestyle configured"),
            )

            if self._event_emitter is not None:
                try:
                    await self._event_emitter.emit(event)
                except Exception:
                    logger.warning("Failed to emit FreestyleConfiguredEvent")

            logger.info("freestyle_configured event=%s", event)

            return replace(
                normalized,
                success=SuccessFlag(True),
                applied_modules=metrics.applied_modules,
                message=Prompt("Freestyle configured"),
            )

        except Exception:
            logger.exception("Freestyle configuration failed")
            return await self._failure(
                normalized,
                Prompt(f"[{RenderErrorCategory.EXECUTION.value}] Freestyle configuration failed"),
            )

    # ─── Block 3: Module Helpers ───
    async def _normalize(self, request: FreestyleVO) -> FreestyleVO:
        return replace(request, modules=tuple(str(m).upper() for m in request.modules))

    async def _validate(self, request: FreestyleVO) -> RenderError | None:
        if not str(request.view_layer_name).strip():
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("view_layer_name is required"),
            )

        if not (MIN_LINE_WIDTH <= float(request.line_width) <= MAX_LINE_WIDTH):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"line_width must be between {MIN_LINE_WIDTH} and {MAX_LINE_WIDTH}"),
            )

        if len(request.color) != 4 or any(not (0.0 <= float(c) <= 1.0) for c in request.color):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("color must be a 4-tuple of RGBA values in 0.0..1.0"),
            )

        if not (MIN_STROKE_LENGTH <= float(request.stroke_length) <= MAX_STROKE_LENGTH):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"stroke_length must be between {MIN_STROKE_LENGTH} and {MAX_STROKE_LENGTH}"),
            )

        if not (MIN_MODULE_VISIBILITY <= float(request.module_visibility) <= MAX_MODULE_VISIBILITY):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(
                    f"module_visibility must be between {MIN_MODULE_VISIBILITY} and {MAX_MODULE_VISIBILITY}"
                ),
            )

        for mod in request.modules:
            if mod not in VALID_FREESTYLE_MODULES:
                valid = ", ".join(sorted(VALID_FREESTYLE_MODULES))
                return RenderError(
                    category=RenderErrorCategory.VALIDATION,
                    message=Prompt(f"Unsupported Freestyle module: {mod}. Valid: {valid}"),
                )

        return None

    async def _execute_blender_code(self, code: PythonCode) -> Prompt:
        return await self._code_executor.execute_python(code)

    async def _failure(self, request: FreestyleVO, message: Prompt) -> FreestyleVO:
        return replace(
            request,
            success=SuccessFlag(False),
            error_summary=str(message),
            message=message,
        )

    def __repr__(self) -> str:
        return "RenderFreestyleExecutor()"
