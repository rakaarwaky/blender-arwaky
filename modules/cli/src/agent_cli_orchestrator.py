"""Agent: CLI orchestrator.

Coordinates CLI capabilities through contracts only.

Agent layer:
- orchestration only
- zero I/O
- zero business logic
- zero domain computation
- depends only on contracts and taxonomy
"""

from __future__ import annotations

from modules.cli.src.contract_cli_aggregate import ICliOperateAggregate
from modules.cli.src.contract_cli_protocol import IRegistryProtocol
from modules.cli.src.taxonomy_cli_constant import REGISTRY_DEFAULT_PORT
from modules.cli.src.taxonomy_cli_vo import BlenderPid, CliResultVo, RegistryStateVo
from modules.shared.src.taxonomy_core_vo import FilePath, PortNumber


class CliOrchestrator(ICliOperateAggregate):
    """Orchestrates CLI registry operations behind the aggregate contract."""

    # ─── Block 1: Module Declaration ───
    def __init__(self, registry: IRegistryProtocol) -> None:
        self._registry = registry

    # ─── Block 2: Module Contract ───
    def registry_state(self) -> RegistryStateVo:
        """Delegate registry state read to the capability layer."""
        return self._registry.get_state()

    def get_state(self) -> RegistryStateVo:
        """Delegate registry state read to the capability layer."""
        return self._registry.get_state()

    def get_active(self) -> FilePath | None:
        """Delegate active entity read to the capability layer."""
        return self._registry.get_active()

    def get_port(self) -> PortNumber:
        """Delegate port read to the capability layer."""
        return self._registry.get_port()

    def get_pid(self) -> BlenderPid | None:
        """Delegate PID read to the capability layer."""
        return self._registry.get_pid()

    def is_active(self) -> bool:
        """Delegate active-state check to the capability layer."""
        return self._registry.is_active()

    def set_active(self, filepath: FilePath, pid: BlenderPid, port: PortNumber = REGISTRY_DEFAULT_PORT) -> None:
        """Delegate active-instance registration to the capability layer."""
        self._registry.set_active(filepath, pid, port)

    def clear(self) -> None:
        """Delegate active-state clearing to the capability layer."""
        self._registry.clear()

    def assert_no_active(self) -> CliResultVo | None:
        """Delegate no-active assertion to the capability layer."""
        return self._registry.assert_no_active()

    def assert_active(self, filepath: FilePath) -> CliResultVo | None:
        """Delegate active-state assertion to the capability layer."""
        return self._registry.assert_active(filepath)

    # ─── Block 3: Module Helpers ───
    @property
    def registry(self) -> IRegistryProtocol:
        """Expose the registry protocol for composition consumers."""
        return self._registry
