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
from .contract_launch_protocol import ILaunchProtocol
from .contract_launcher_operate_aggregate import ILauncherOperateAggregate
from .contract_locate_register_protocol import ILocateRegisterProtocol
from .contract_persist_state_protocol import IPersistStateProtocol
from .contract_runtime_status_protocol import IRuntimeStatusProtocol
from .contract_shutdown_protocol import IShutdownProtocol

__all__ = [
    "ILauncherOperateAggregate",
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
