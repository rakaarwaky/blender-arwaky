"""Composition root for the VSE AES feature."""

from __future__ import annotations

from .agent_vse_orchestrator import VseOrchestrator
from .capabilities_vse_effect_executor import VseEffectExecutor
from .capabilities_vse_proxy_executor import VseProxyExecutor
from .capabilities_vse_render_executor import VseRenderExecutor
from .capabilities_vse_retiming_executor import VseRetimingExecutor
from .capabilities_vse_strip_executor import VseStripExecutor
from .capabilities_vse_text_executor import VseTextExecutor
from .capabilities_vse_timeline_executor import VseTimelineExecutor


class VseContainer:
    """Wire the seven VSE subsystem executors to the VSE agent orchestrator."""

    def __init__(self, code_executor: object) -> None:
        self._orchestrator = VseOrchestrator(
            strip=VseStripExecutor(code_executor),
            timeline=VseTimelineExecutor(code_executor),
            effect=VseEffectExecutor(code_executor),
            retiming=VseRetimingExecutor(code_executor),
            text=VseTextExecutor(code_executor),
            proxy=VseProxyExecutor(code_executor),
            sequence_render=VseRenderExecutor(code_executor),
        )

    @property
    def aggregate(self) -> VseOrchestrator:
        return self._orchestrator

    def get_orchestrator(self) -> VseOrchestrator:
        return self._orchestrator


def create_vse_container(code_executor: object) -> VseContainer:
    """Create a VseContainer wired to the injected gateway executor."""
    return VseContainer(code_executor)


def create_vse_feature(code_executor: object) -> VseOrchestrator:
    """Create the fully wired VSE feature aggregate."""
    return VseContainer(code_executor).aggregate
