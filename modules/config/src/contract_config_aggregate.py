"""Contract: Config aggregate facade.

Single dispatch entry point over the config feature. Callers pass one
config-operation request VO — a union of the operation request VOs declared
in ``taxonomy_config_vo`` — and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_config_protocol``; this aggregate is the one entry point over
the config feature.

Implemented by Agent layer (ConfigOrchestrator). Surface layer depends on it.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.shared.src.taxonomy_core_vo import ConfigMetadata

from .taxonomy_config_constant import EVENT_RING_BUFFER_SIZE
from .taxonomy_config_vo import (
    ConfigEventLimit,
    ConfigOperationRequest,
    ConfigOperationResult,
    SettingsSnapshot,
)

DEFAULT_CONFIG_EVENT_LIMIT: ConfigEventLimit = ConfigEventLimit(EVENT_RING_BUFFER_SIZE)


class IConfigAggregate(ABC):
    """Aggregate facade for the config feature.

    Surface layer delegates all config operations through this interface.
    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_config_protocol``.
    """

    @abstractmethod
    def execute(
        self,
        request: ConfigOperationRequest,
    ) -> ConfigOperationResult | ConfigMetadata | SettingsSnapshot:
        """Dispatch one config operation by the request VO type."""
        ...
