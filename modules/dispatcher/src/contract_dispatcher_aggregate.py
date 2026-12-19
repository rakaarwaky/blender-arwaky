"""Dispatcher domain contract: dispatcher aggregate (ABC).

Agent implements this aggregate. Surface layers depend on it.
Facade for action dispatch operations: discovery, validation, dispatch, normalization.
"""

from __future__ import annotations

from .contract_action_discovery_protocol import IActionDiscoveryProtocol
from .contract_background_submit_protocol import IBackgroundSubmitProtocol
from .contract_catalog_registration_protocol import ICatalogRegistrationProtocol
from .contract_request_validation_protocol import IRequestValidationProtocol
from .contract_result_normalization_protocol import IResultNormalizationProtocol
from .contract_sync_dispatch_protocol import ISyncDispatchProtocol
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
