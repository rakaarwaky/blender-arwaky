"""Launcher domain — merged protocol contracts.

Merged from:
- contract_launch_protocol (FR-LAU-002: Launch Application)
- contract_locate_register_protocol (FR-LAU-001: Locate and Register Application)
- contract_persist_state_protocol (FR-LAU-005: Persist Runtime State)
- contract_runtime_status_protocol (FR-LAU-004: Check Runtime Status)
- contract_shutdown_protocol (FR-LAU-003: Shut Down Application)

Capability implements these protocols. The Agent layer depends on them.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.shared.src.taxonomy_core_vo import FilePath

from .taxonomy_launcher_vo import (
    LauncherConfigVO,
    LaunchOutcomeVO,
    LaunchRequestVO,
    PersistenceOutcomeVO,
    ProbeDepth,
    RegistrationOutcomeVO,
    RuntimeStateVO,
    RuntimeStatusVO,
    ShutdownOutcomeVO,
)


class ILaunchProtocol(ABC):
    """Protocol interface for launching the Blender process with readiness wait."""

    @abstractmethod
    def launch(self, request: LaunchRequestVO) -> LaunchOutcomeVO:
        """Start Blender with the integration component active and confirm readiness."""
        ...


class ILocateRegisterProtocol(ABC):
    """Protocol interface for discovering and registering the Blender executable."""

    @abstractmethod
    def locate_and_register(self, config: LauncherConfigVO, override: FilePath | None = None) -> RegistrationOutcomeVO:
        """Discover, validate, and register a Blender executable per discovery order."""
        ...


class IPersistStateProtocol(ABC):
    """Protocol interface for corruption-safe runtime state persistence."""

    @abstractmethod
    def persist(self, state: RuntimeStateVO) -> PersistenceOutcomeVO:
        """Atomically persist runtime state; corrupt reads fall back to empty."""
        ...

    @abstractmethod
    def load(self) -> RuntimeStateVO | None:
        """Load persisted state, returning None on missing/corrupt content."""
        ...


class IRuntimeStatusProtocol(ABC):
    """Protocol interface for verifying true process liveness and staleness."""

    @abstractmethod
    def check_status(self, depth: ProbeDepth = ProbeDepth.LIGHTWEIGHT) -> RuntimeStatusVO:
        """Verify actual liveness (not persisted state) and classify runtime state."""
        ...


class IShutdownProtocol(ABC):
    """Protocol interface for graceful-then-force shutdown of the Blender process."""

    @abstractmethod
    def shutdown(self, force: bool = False, allow_escalation: bool = True) -> ShutdownOutcomeVO:
        """Stop Blender gracefully, escalating to force termination when allowed."""
        ...
