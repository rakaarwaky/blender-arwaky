"""Launcher domain — taxonomy types and contracts for the launcher feature.

Provides Value Objects, Errors, Constants, Events, 5 individual Protocol
interfaces, and the Aggregate facade for all 5 launcher operations per the
Launcher FRD (FR-LAU-001..005).
"""

from . import (
    taxonomy_launcher_constant,
    taxonomy_launcher_error,
    taxonomy_launcher_event,
    taxonomy_launcher_vo,
)
from .contract_launcher_operate_aggregate import ILauncherOperateAggregate
from .contract_launcher_protocol import (
    ILaunchProtocol,
    ILocateRegisterProtocol,
    IPersistStateProtocol,
    IRuntimeStatusProtocol,
    IShutdownProtocol,
)
from .root_launcher_container import create_launcher_feature

__all__ = [
    "ILauncherOperateAggregate",
    "create_launcher_feature",
    "ILaunchProtocol",
    "ILocateRegisterProtocol",
    "IPersistStateProtocol",
    "IRuntimeStatusProtocol",
    "IShutdownProtocol",
    "taxonomy_launcher_constant",
    "taxonomy_launcher_error",
    "taxonomy_launcher_event",
    "taxonomy_launcher_vo",
]
