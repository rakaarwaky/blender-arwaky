"""Capability: Render color management configuration executor.

FR-RND-007: Configure color management.
"""

from __future__ import annotations

import logging
from dataclasses import replace

from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPythonCodeExecutorProtocol,
    IRenderColorManagementProtocol,
)
from modules.render.src.taxonomy_render_constant import (
    MAX_LOOK_LENGTH,
    VALID_DISPLAY_DEVICES,
    VALID_VIEW_TRANSFORMS,
)
from modules.render.src.taxonomy_render_error import (
    RenderError,
    RenderErrorCategory,
)
from modules.render.src.taxonomy_render_event import ColorManagementConfiguredEvent
from modules.render.src.taxonomy_render_vo import ColorManagementVO
from modules.render.src.utility_render_code_builder import build_color_management_code
from modules.render.src.utility_render_result_parser import parse_color_management_result
from modules.shared.src.taxonomy_core_vo import (
    Prompt,
    PythonCode,
    SuccessFlag,
)

logger = logging.getLogger("BlenderMCPServer")


class RenderColorManagementExecutor(IRenderColorManagementProtocol):
    """Capability for FR-RND-007: color management configuration."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def configure_color_management(self, request: ColorManagementVO) -> ColorManagementVO:
        """Configure scene color-management pipeline."""
        validation_error = await self._validate(request)
        if validation_error is not None:
            return await self._failure(request, validation_error.to_prompt())

        try:
            code = build_color_management_code(request)
            raw = await self._execute_blender_code(code)
            metrics = parse_color_management_result(raw)

            event = ColorManagementConfiguredEvent(
                correlation_id=request.correlation_id,
                success=SuccessFlag(True),
                applied_view_transform=metrics.applied_view_transform or request.view_transform,
                applied_look=metrics.applied_look,
                message=Prompt("Color management configured"),
            )

            if self._event_emitter is not None:
                try:
                    await self._event_emitter.emit(event)
                except Exception:
                    logger.warning("Failed to emit ColorManagementConfiguredEvent")

            logger.info("color_management_configured event=%s", event)

            return replace(
                request,
                success=SuccessFlag(True),
                applied_view_transform=metrics.applied_view_transform or request.view_transform,
                applied_look=metrics.applied_look,
                message=Prompt("Color management configured"),
            )

        except Exception:
            logger.exception("Color management configuration failed")
            return await self._failure(
                request,
                Prompt(f"[{RenderErrorCategory.EXECUTION.value}] Color management configuration failed"),
            )

    # ─── Block 3: Module Helpers ───
    async def _validate(self, request: ColorManagementVO) -> RenderError | None:
        if request.view_transform not in VALID_VIEW_TRANSFORMS:
            valid_list = ", ".join(sorted(VALID_VIEW_TRANSFORMS))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported view_transform: {request.view_transform}. Valid: {valid_list}"),
            )

        if request.display_device not in VALID_DISPLAY_DEVICES:
            valid_list = ", ".join(sorted(VALID_DISPLAY_DEVICES))
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"Unsupported display_device: {request.display_device}. Valid: {valid_list}"),
            )

        if request.look is not None and len(request.look) > MAX_LOOK_LENGTH:
            return RenderError(
                category=RenderErrorCategory.VALIDATION,
                message=Prompt(f"look must be <= {MAX_LOOK_LENGTH} characters"),
            )

        return None

    async def _execute_blender_code(self, code: PythonCode) -> Prompt:
        return await self._code_executor.execute_python(code)

    async def _failure(self, request: ColorManagementVO, message: Prompt) -> ColorManagementVO:
        return replace(
            request,
            success=SuccessFlag(False),
            error_summary=str(message),
            message=message,
        )

    def __repr__(self) -> str:
        return "RenderColorManagementExecutor()"
