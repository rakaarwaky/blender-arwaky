"""Capability: Render view layer configuration executor.

FR-RND-006: Configure view layer.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPythonCodeExecutorProtocol,
    IRenderViewLayerProtocol,
)
from modules.render.src.taxonomy_render_constant import (
    MAX_EXPOSURE,
    MAX_LOOK_LENGTH,
    MAX_VIEW_LAYER_NAME_LENGTH,
    MIN_EXPOSURE,
    RENDER_ENGINE_WORKBENCH,
    VALID_RENDER_PASSES,
)
from modules.render.src.taxonomy_render_error import (
    RenderError,
    RenderErrorCategory,
)
from modules.render.src.taxonomy_render_event import ViewLayerConfiguredEvent
from modules.render.src.taxonomy_render_vo import ViewLayerVO
from modules.render.src.utility_render_code_builder import build_view_layer_code
from modules.render.src.utility_render_result_parser import parse_view_layer_result
from modules.shared.src.taxonomy_core_vo import (
    Prompt,
    PythonCode,
    SuccessFlag,
)

logger = logging.getLogger("BlenderMCPServer")


class RenderViewLayerExecutor(IRenderViewLayerProtocol):
    """Capability for FR-RND-006: view layer configuration."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_view_layer(self, request: ViewLayerVO) -> ViewLayerVO:
        """Create and manage per-view-layer render passes and EEVEE behavior."""
        normalized = await self._normalize(request)
        validation_error = await self._validate(normalized)
        if validation_error is not None:
            return await self._failure(normalized, validation_error.to_prompt())

        try:
            code = build_view_layer_code(normalized)
            raw = await self._execute_blender_code(code)
            metrics = parse_view_layer_result(raw)

            if not metrics.resolved_layer_ref.strip():
                return await self._failure(
                    normalized,
                    Prompt(f"[{RenderErrorCategory.SCENE_STATE.value}] View layer could not be resolved"),
                )

            event = ViewLayerConfiguredEvent(
                correlation_id=normalized.correlation_id,
                success=SuccessFlag(True),
                resolved_layer_ref=metrics.resolved_layer_ref,
                applied_passes=metrics.applied_passes,
                message=Prompt("View layer configured"),
            )

            if self._event_emitter is not None:
                try:
                    await self._event_emitter.emit(event)
                except Exception:
                    logger.warning("Failed to emit ViewLayerConfiguredEvent")

            logger.info("view_layer_configured event=%s", event)

            return replace(
                normalized,
                success=SuccessFlag(True),
                resolved_layer_ref=metrics.resolved_layer_ref,
                applied_passes=metrics.applied_passes,
                message=Prompt("View layer configured"),
            )

        except Exception:
            logger.exception("View layer configuration failed")
            return await self._failure(
                normalized,
                Prompt(f"[{RenderErrorCategory.SCENE_STATE.value}] View layer configuration failed"),
            )

    # ─── Block 3: Module Helpers ───
    async def _normalize(self, request: ViewLayerVO) -> ViewLayerVO:
        passes = tuple(str(p).upper() for p in request.passes)
        render_engine = request.render_engine.upper() if request.render_engine is not None else None
        return replace(request, passes=passes, render_engine=render_engine)

    async def _validate(self, request: ViewLayerVO) -> RenderError | None:
        name = str(request.view_layer_name).strip()
        if not name or len(name) > MAX_VIEW_LAYER_NAME_LENGTH:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"view_layer_name must be 1..{MAX_VIEW_LAYER_NAME_LENGTH} characters"),
            )

        if request.render_engine == RENDER_ENGINE_WORKBENCH and request.passes:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt("Render passes are not supported on BLENDER_WORKBENCH"),
            )

        for pass_name in request.passes:
            if pass_name not in VALID_RENDER_PASSES:
                valid = ", ".join(sorted(VALID_RENDER_PASSES))
                return RenderError(
                    category=RenderErrorCategory.VALIDATION,
                    message=Prompt(f"Unsupported render pass: {pass_name}. Valid: {valid}"),
                )

        if not (MIN_EXPOSURE <= float(request.exposure) <= MAX_EXPOSURE):
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"exposure must be between {MIN_EXPOSURE} and {MAX_EXPOSURE}"),
            )

        if request.look is not None and len(request.look) > MAX_LOOK_LENGTH:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"look must be <= {MAX_LOOK_LENGTH} characters"),
            )

        return None

    async def _execute_blender_code(self, code: PythonCode) -> Prompt:
        return await self._code_executor.execute_python(code)

    async def _failure(self, request: ViewLayerVO, message: Prompt) -> ViewLayerVO:
        return replace(
            request,
            success=SuccessFlag(False),
            error_summary=str(message),
            message=message,
        )

    def __repr__(self) -> str:
        return "RenderViewLayerExecutor()"
