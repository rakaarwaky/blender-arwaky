"""Root layer: Render DI container.

Wires render capabilities to the agent orchestrator.
"""

from __future__ import annotations

import threading
from typing import TYPE_CHECKING

from modules.gateway.src.contract_gateway_protocol import ICodeExecutionProtocol
from modules.job.src.contract_job_protocol import (
    IJobCapacity,
)
from modules.render.src.contract_render_protocol import (
    IEventEmitterProtocol,
    IPathValidatorProtocol,
    IPythonCodeExecutorProtocol,
)
from modules.security.src.contract_security_protocol import (
    IValidatePathProtocol,
)

if TYPE_CHECKING:
    from .agent_render_orchestrator import RenderOrchestrator


class RenderContainer:
    """Dependency injection container for render feature."""

    def __init__(
        self,
        code_executor: IPythonCodeExecutorProtocol | ICodeExecutionProtocol,
        security_validator: IPathValidatorProtocol | IValidatePathProtocol | None = None,
        job_capacity: IJobCapacity | None = None,
        event_emitter: IEventEmitterProtocol | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._security_validator = security_validator
        self._job_capacity = job_capacity
        self._event_emitter = event_emitter
        self._lock = threading.Lock()
        self._orchestrator: RenderOrchestrator | None = None

    def get_orchestrator(self) -> RenderOrchestrator:
        """Return fully wired RenderOrchestrator singleton."""
        if self._orchestrator is not None:
            return self._orchestrator

        with self._lock:
            if self._orchestrator is not None:
                return self._orchestrator

            from .agent_render_orchestrator import RenderOrchestrator
            from .capabilities_render_bake_executor import RenderBakeExecutor
            from .capabilities_render_camera_config_executor import (
                RenderCameraConfigExecutor,
            )
            from .capabilities_render_color_management_executor import (
                RenderColorManagementExecutor,
            )
            from .capabilities_render_freestyle_executor import (
                RenderFreestyleExecutor,
            )
            from .capabilities_render_hdri_config_executor import (
                RenderHdriConfigExecutor,
            )
            from .capabilities_render_scene_image_executor import (
                RenderSceneImageExecutor,
            )
            from .capabilities_render_settings_executor import (
                RenderSettingsExecutor,
            )
            from .capabilities_render_view_layer_executor import (
                RenderViewLayerExecutor,
            )
            from .capabilities_render_viewport_capture_executor import (
                RenderViewportCaptureExecutor,
            )

            # Only filesystem-path-bearing executors (viewport capture, scene render, HDRI)
            # require security_validator; the remaining 6 operate purely on in-memory Blender datablocks.
            viewport_capture = RenderViewportCaptureExecutor(
                self._code_executor,
                self._security_validator,
                self._event_emitter,
            )
            scene_image = RenderSceneImageExecutor(
                self._code_executor,
                self._security_validator,
                self._job_capacity,
                self._event_emitter,
            )
            camera_config = RenderCameraConfigExecutor(
                self._code_executor,
                self._event_emitter,
            )
            hdri_config = RenderHdriConfigExecutor(
                self._code_executor,
                self._security_validator,
                self._event_emitter,
            )
            render_settings = RenderSettingsExecutor(
                self._code_executor,
                self._event_emitter,
            )
            view_layer = RenderViewLayerExecutor(
                self._code_executor,
                self._event_emitter,
            )
            color_management = RenderColorManagementExecutor(
                self._code_executor,
                self._event_emitter,
            )
            bake = RenderBakeExecutor(
                self._code_executor,
                self._event_emitter,
            )
            freestyle = RenderFreestyleExecutor(
                self._code_executor,
                self._event_emitter,
            )

            self._orchestrator = RenderOrchestrator(
                viewport_capture=viewport_capture,
                scene_image=scene_image,
                camera_config=camera_config,
                hdri_config=hdri_config,
                render_settings=render_settings,
                view_layer=view_layer,
                color_management=color_management,
                bake=bake,
                freestyle=freestyle,
            )

        return self._orchestrator

    def shutdown(self) -> None:
        """Reset container state."""
        with self._lock:
            self._orchestrator = None

    def __repr__(self) -> str:
        return "RenderContainer()"


def create_render_container(
    code_executor: IPythonCodeExecutorProtocol | ICodeExecutionProtocol,
    security_validator: IPathValidatorProtocol | IValidatePathProtocol | None = None,
    job_capacity: IJobCapacity | None = None,
    event_emitter: IEventEmitterProtocol | None = None,
) -> RenderContainer:
    """Factory for RenderContainer."""
    return RenderContainer(
        code_executor=code_executor,
        security_validator=security_validator,
        job_capacity=job_capacity,
        event_emitter=event_emitter,
    )
