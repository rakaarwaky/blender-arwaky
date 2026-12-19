"""Launcher domain contract: launcher operate aggregate (ABC).

The Agent implements this aggregate. Surface layers depend on it.
Single entry point over the launcher feature; the per-operation capability
seams live in the protocols it inherits from contract_launcher_protocol.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .contract_launcher_protocol import (
    ILaunchProtocol,
    ILocateRegisterProtocol,
    IPersistStateProtocol,
    IRuntimeStatusProtocol,
    IShutdownProtocol,
)
from .taxonomy_launcher_vo import LaunchOutcomeVO, LaunchRequestVO


class ILauncherOperateAggregate(ABC,
    ILocateRegisterProtocol,
    ILaunchProtocol,
    IShutdownProtocol,
    IRuntimeStatusProtocol,
    IPersistStateProtocol,
):
    """Aggregate facade for the launcher feature.

    Single entry point: launch_and_verify. The remaining launcher operations
    (locate/register, shutdown, status, persist) are capability seams
    inherited from the protocol ABCs in contract_launcher_protocol.
    The Agent orchestrator implements this interface.
    """

    @abstractmethod
    def launch_and_verify(self, request: LaunchRequestVO | None = None) -> LaunchOutcomeVO:
        """FR-LAU-002: Launch Blender, confirm readiness, and persist process state."""
        ...
