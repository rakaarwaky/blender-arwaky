"""Root layer: Sculpting DI container.

Wires sculpting capabilities to the agent orchestrator.
"""

from __future__ import annotations

import threading
from collections.abc import Callable, Coroutine
from typing import Any

from .agent_sculpting_orchestrator import SculptingOrchestrator

Emitter = Callable[[object], Coroutine[object, object, object]]


class SculptingContainer:
    """Dependency injection container for the sculpting feature.

    The synchronous ``threading.Lock``, ``get_orchestrator``, ``aggregate``
    alias, and ``shutdown`` mirror the AES ``root_*_container`` convention
    used by ``SceneContainer``/``RenderContainer``/``AssetContainer``.
    ``aggregate`` and ``shutdown`` are consumed only by the sculpting
    contract tests; no production caller resets the container.
    """

    def __init__(
        self,
        code_executor: Any,
        event_emitter: Emitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter
        self._lock = threading.Lock()
        self._orchestrator: SculptingOrchestrator | None = None

    def get_orchestrator(self) -> SculptingOrchestrator:
        """Return fully wired SculptingOrchestrator singleton."""
        if self._orchestrator is not None:
            return self._orchestrator

        with self._lock:
            if self._orchestrator is not None:
                return self._orchestrator

            from .capabilities_sculpting_brush_executor import SculptingBrushExecutor
            from .capabilities_sculpting_dyntopo_executor import SculptingDyntopoExecutor
            from .capabilities_sculpting_face_set_executor import SculptingFaceSetExecutor
            from .capabilities_sculpting_mask_executor import SculptingMaskExecutor
            from .capabilities_sculpting_mode_executor import SculptingModeExecutor
            from .capabilities_sculpting_remesh_executor import SculptingRemeshExecutor

            self._orchestrator = SculptingOrchestrator(
                mode=SculptingModeExecutor(self._code_executor, self._event_emitter),
                brush=SculptingBrushExecutor(self._code_executor, self._event_emitter),
                dyntopo=SculptingDyntopoExecutor(self._code_executor, self._event_emitter),
                remesh=SculptingRemeshExecutor(self._code_executor, self._event_emitter),
                mask=SculptingMaskExecutor(self._code_executor, self._event_emitter),
                face_set=SculptingFaceSetExecutor(self._code_executor, self._event_emitter),
            )

        return self._orchestrator

    @property
    def aggregate(self) -> SculptingOrchestrator:
        """Alias returning the wired SculptingOrchestrator (used by contract tests)."""
        return self.get_orchestrator()

    def shutdown(self) -> None:
        """Reset container state (used by contract tests)."""
        with self._lock:
            self._orchestrator = None

    def __repr__(self) -> str:
        return "SculptingContainer()"


def create_sculpting_container(
    code_executor: Any,
    event_emitter: Emitter | None = None,
) -> SculptingContainer:
    """Factory for SculptingContainer."""
    return SculptingContainer(
        code_executor=code_executor,
        event_emitter=event_emitter,
    )


def create_sculpting_feature(
    code_executor: Any,
    event_emitter: Emitter | None = None,
) -> SculptingOrchestrator:
    """Create the fully wired Sculpting feature aggregate."""
    return create_sculpting_container(
        code_executor=code_executor,
        event_emitter=event_emitter,
    ).get_orchestrator()
