from __future__ import annotations

from modules.cli.src.agent_cli_orchestrator import CliOrchestrator
from modules.cli.src.capabilities_cli_registry import Registry
from modules.cli.src.taxonomy_cli_vo import RegistryStateVo


class _FakeRegistry:
    def __init__(self, state: RegistryStateVo) -> None:
        self._state = state

    def get_state(self) -> RegistryStateVo:
        return self._state

    def assert_active(self, filepath: object) -> object:
        assert filepath is not None
        return None

    def assert_no_active(self) -> object:
        return None


def test_cli_orchestrator_delegates_registry_state() -> None:
    state = RegistryStateVo()
    orchestrator = CliOrchestrator(_FakeRegistry(state))
    assert orchestrator.registry_state() is state
    assert orchestrator.registry is not None


def test_cli_orchestrator_uses_real_registry() -> None:
    orchestrator = CliOrchestrator(Registry())
    assert isinstance(orchestrator.registry_state(), RegistryStateVo)
