"""CLI domain contract: cli operate aggregate (ABC).

The Agent implements this aggregate. Surface layers depend on it.
Single entry point over the CLI registry feature.
"""

from __future__ import annotations

from abc import abstractmethod

from .contract_cli_protocol import IRegistryProtocol
from .taxonomy_cli_vo import RegistryStateVo


class ICliOperateAggregate(IRegistryProtocol):
    """Aggregate facade for the CLI registry feature.

    Single entry point: registry_state. The remaining registry operations
    are capability seams inherited from IRegistryProtocol.
    """

    @abstractmethod
    def registry_state(self) -> RegistryStateVo:
        """Return the current registry state VO."""
        ...
