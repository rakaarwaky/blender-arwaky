"""Shared domain — merged cross-cutting protocol contracts.

Merged from:
- contract_command_catalog_protocol.py (Common contract: command catalog port interface)
- contract_execute_action_protocol.py (Cross-cutting contract: execute action protocol)
- contract_wave_feature_protocol.py (Shared protocol marker for feature capability implementations)
- contract_workflow_protocol.py (Cross-cutting contract: workflow protocol)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol

from .taxonomy_command_catalog_constant import CommandSpec
from .taxonomy_core_vo import (
    ActionName,
    Details,
    DomainRef,
    ObjectName,
    Prompt,
    SuccessFlag,
)


class ICommandCatalogProtocol(ABC):
    """Port interface for querying the command catalog."""

    @abstractmethod
    def get_command_spec(self, action: ActionName) -> CommandSpec | None:
        """Retrieve command spec for a named action."""
        ...

    @abstractmethod
    def list_actions(self) -> list[ActionName]:
        """Return all available action names."""
        ...

    @abstractmethod
    def filter_by_domain(self, domain: DomainRef) -> dict[ActionName, CommandSpec]:
        """Return command specs filtered by domain."""
        ...


class IExecuteActionProtocol(ABC):
    """Entry point interface for executing any BlenderArwaky action."""

    @abstractmethod
    async def execute(self, action: ActionName, args: Details | None = None) -> Prompt:
        """Dispatch an action to the orchestrator."""
        ...


class IWaveFeatureProtocol(Protocol):
    _taxonomy_type = ObjectName
    """Boundary implemented by feature capabilities and consumed by agents."""


class IWorkflowProtocol(ABC):
    """Business logic interface for complex multi-step workflows."""

    @abstractmethod
    async def create_basic_scene(self, prompt: Prompt) -> SuccessFlag:
        """Create a basic scene.

        Concrete workflow implementations must provide the orchestration logic;
        the protocol intentionally has no executable fallback behavior.
        """
        ...
