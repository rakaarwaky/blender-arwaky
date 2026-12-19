"""Dispatcher domain contract: dispatcher aggregate (ABC).

Agent implements this aggregate. Surface layers depend on it.
Facade for action dispatch operations: discovery, validation, dispatch, normalization.
"""

from __future__ import annotations

from .contract_dispatcher_protocol import (
    IActionDiscoveryProtocol,
    IBackgroundSubmitProtocol,
    ICatalogRegistrationProtocol,
    IRequestValidationProtocol,
    IResultNormalizationProtocol,
    ISyncDispatchProtocol,
)
from .taxonomy_action_command_vo import ActionCommandVO
from .taxonomy_unified_result_envelope_vo import UnifiedResultEnvelopeVO


class IDispatcherAggregate(
    ICatalogRegistrationProtocol,
    IActionDiscoveryProtocol,
    IRequestValidationProtocol,
    ISyncDispatchProtocol,
    IBackgroundSubmitProtocol,
    IResultNormalizationProtocol,
):
    """Aggregate facade for dispatcher operations.

    Agent implements this aggregate (DispatcherOrchestrator). Surface layers depend on it.
    Provides action discovery, request validation, synchronous dispatch, background submission, and result normalization.
    """

    def execute_action(
        self,
        request: ActionCommandVO,
    ) -> UnifiedResultEnvelopeVO:
        """Execute action facade method."""
        ...
