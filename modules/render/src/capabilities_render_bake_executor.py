"""Capability: Render texture bake executor.

FR-RND-008: Bake selected objects into textures.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPythonCodeExecutorProtocol,
    IRenderBakeProtocol,
)
from modules.render.src.taxonomy_render_constant import (
    MAX_BAKE_MARGIN,
    MAX_RESOLUTION,
    MIN_BAKE_MARGIN,
    MIN_RESOLUTION,
    VALID_BAKE_TYPES,
    VALID_IMAGE_COLOR_MODES,
)
from modules.render.src.taxonomy_render_error import (
    RenderError,
    RenderErrorCategory,
)
from modules.render.src.taxonomy_render_event import BakeCompletedEvent
from modules.render.src.taxonomy_render_vo import BakeVO
from modules.render.src.utility_render_code_builder import build_bake_code
from modules.render.src.utility_render_result_parser import parse_bake_result
from modules.shared.src.taxonomy_core_vo import (
    Prompt,
    PythonCode,
    SuccessFlag,
)

logger = logging.getLogger("BlenderMCPServer")


class RenderBakeExecutor(IRenderBakeProtocol):
    """Capability for FR-RND-008: texture bake operation."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def bake_objects(self, request: BakeVO) -> BakeVO:
        """Bake selected objects into target image texture."""
        normalized = await self._normalize(request)
        validation_error = await self._validate(normalized)
        if validation_error is not None:
            return await self._failure(normalized, validation_error.to_prompt())

        try:
            code = build_bake_code(normalized)
            raw = await self._execute_blender_code(code)
            metrics = parse_bake_result(raw)

            if not metrics.baked_image_ref.strip():
                return await self._failure(
                    normalized,
                    Prompt(f"[{RenderErrorCategory.RENDER_OUTPUT.value}] Bake failed: target image not resolved"),
                )

            event = BakeCompletedEvent(
                correlation_id=normalized.correlation_id,
                success=SuccessFlag(True),
                baked_image_ref=metrics.baked_image_ref,
                message=Prompt("Bake completed"),
            )

            if self._event_emitter is not None:
                try:
                    await self._event_emitter.emit(event)
                except Exception:
                    logger.warning("Failed to emit BakeCompletedEvent")

            logger.info("bake_completed event=%s", event)

            return replace(
                normalized,
                success=SuccessFlag(True),
                baked_image_ref=metrics.baked_image_ref,
                message=Prompt("Bake completed"),
            )

        except Exception:
            logger.exception("Bake operation failed")
            return await self._failure(
                normalized,
                Prompt(f"[{RenderErrorCategory.EXECUTION.value}] Bake operation failed"),
            )

    # ─── Block 3: Module Helpers ───
    async def _normalize(self, request: BakeVO) -> BakeVO:
        return replace(
            request,
            bake_type=str(request.bake_type).upper(),
            color_mode=str(request.color_mode).upper(),
        )

    async def _validate(self, request: BakeVO) -> RenderError | None:
        if not request.target_objects:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("At least one target object is required for baking"),
            )

        if request.bake_type not in VALID_BAKE_TYPES:
            valid = ", ".join(sorted(VALID_BAKE_TYPES))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported bake_type: {request.bake_type}. Valid: {valid}"),
            )

        if not (MIN_BAKE_MARGIN <= int(request.margin) <= MAX_BAKE_MARGIN):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"margin must be between {MIN_BAKE_MARGIN} and {MAX_BAKE_MARGIN}"),
            )

        if not (MIN_RESOLUTION <= int(request.image_resolution_x) <= MAX_RESOLUTION) or not (
            MIN_RESOLUTION <= int(request.image_resolution_y) <= MAX_RESOLUTION
        ):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Image resolution must be between {MIN_RESOLUTION} and {MAX_RESOLUTION}"),
            )

        if request.color_mode not in VALID_IMAGE_COLOR_MODES:
            valid = ", ".join(sorted(VALID_IMAGE_COLOR_MODES))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported color_mode: {request.color_mode}. Valid: {valid}"),
            )

        if not str(request.image_name).strip():
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("Target image_name is required"),
            )

        return None

    async def _execute_blender_code(self, code: PythonCode) -> Prompt:
        return await self._code_executor.execute_python(code)

    async def _failure(self, request: BakeVO, message: Prompt) -> BakeVO:
        return replace(
            request,
            success=SuccessFlag(False),
            error_summary=str(message),
            message=message,
        )

    def __repr__(self) -> str:
        return "RenderBakeExecutor()"
