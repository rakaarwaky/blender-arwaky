"""Dispatcher domain contract: merged protocol ABCs.

Merged from (alphabetical):
  - contract_action_discovery_protocol.py   FR-DSP-002: Discover Actions
  - contract_background_submit_protocol.py  FR-DSP-005: Submit Background Action
  - contract_catalog_registration_protocol.py FR-DSP-001: Register Action Catalog
  - contract_request_validation_protocol.py  FR-DSP-003: Validate Action Request
  - contract_result_normalization_protocol.py FR-DSP-006: Normalize Operation Result
  - contract_sync_dispatch_protocol.py       FR-DSP-004: Dispatch Synchronous Action

Capability implements these protocols. The Agent layer depends on them.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_action_command_vo import ActionCommandVO
from .taxonomy_action_metadata_vo import ActionMetadataVO
from .taxonomy_discovery_outcome_vo import DiscoveryOutcomeVO
from .taxonomy_raw_outcome_vo import RawOutcomeVO
from .taxonomy_unified_result_envelope_vo import UnifiedResultEnvelopeVO


class IActionDiscoveryProtocol(ABC):
    """Protocol for discovering and listing registered actions."""

    @abstractmethod
    def discover_actions(
        self,
        name_filter: str | None = None,
        capability_filter: str | None = None,
        detail_level: str = "standard",
    ) -> DiscoveryOutcomeVO:
        """Discover actions from the catalog with optional filtering.

        FR-DSP-002: Returns canonical shape to all consumers.
        Filter matching nothing returns empty list, not error.
        """
        ...


class IBackgroundSubmitProtocol(ABC):
    """Protocol for submitting long-running actions as background jobs."""

    @abstractmethod
    def submit_background(self, request: ActionCommandVO) -> UnifiedResultEnvelopeVO:
        """Submit an action for background execution via job feature.

        FR-DSP-005: Creates job, returns task reference. Enforces capacity limits.
        Returns envelope indicating polling is required for final outcome.
        """
        ...


class ICatalogRegistrationProtocol(ABC):
    """Protocol for registering actions into the dispatcher catalog."""

    @abstractmethod
    def register_action(self, metadata: ActionMetadataVO) -> ActionMetadataVO:
        """Register an action in the catalog. Returns enriched metadata with catalog version.

        FR-DSP-001: Duplicate names are rejected or replaced per policy.
        Catalog exposes deterministic ordering sorted by action name.
        """
        ...


class IRequestValidationProtocol(ABC):
    """Protocol for validating action requests against catalog schema."""

    @abstractmethod
    def validate_request(self, request: ActionCommandVO) -> ActionCommandVO:
        """Validate an action request against the catalog.

        FR-DSP-003: Unknown action produces error; invalid params produce field-level detail.
        Generates tracking ID when absent. Does not mutate request or catalog state.
        Returns enriched same VO type with resolved_metadata and validated_tracking_id.
        """
        ...


class IResultNormalizationProtocol(ABC):
    """Protocol for normalizing all dispatcher outcomes into unified envelopes."""

    @abstractmethod
    def normalize_result(
        self,
        raw_outcome: RawOutcomeVO,
    ) -> UnifiedResultEnvelopeVO:
        """Normalize any dispatch or submission outcome into a unified result envelope.

        FR-DSP-006: Never leaks secrets; truncates oversized data; falls back to safe error.
        Returns identical shape for CLI and MCP consumers.
        """
        ...


class ISyncDispatchProtocol(ABC):
    """Protocol for routing validated actions to owning features synchronously."""

    @abstractmethod
    def dispatch_sync(self, request: ActionCommandVO) -> UnifiedResultEnvelopeVO:
        """Route a validated action to its owning feature and return normalized result.

        FR-DSP-004: Enforces timeout, propagates tracking ID, maps domain errors.
        Returns standardized envelope; does not retry non-idempotent actions.
        """
        ...
