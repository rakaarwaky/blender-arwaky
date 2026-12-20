"""Telemetry domain — merged protocol contracts.

Merged from:
- contract_telemetry_classification_protocol.py
  (FR-TLM-002: Classify and Categorize Events)
- contract_telemetry_enrichment_protocol.py
  (FR-TLM-004: Enrich Events with Environment Metadata)
- contract_telemetry_recording_protocol.py
  (FR-TLM-001: Record Anonymous Usage Event)
- contract_telemetry_session_protocol.py
  (FR-TLM-003: Manage Analytics Sessions)
- contract_telemetry_transmission_protocol.py
  (Telemetry transmission boundary)
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence

from modules.shared.src.taxonomy_core_vo import ActionName, EnabledFlag, SessionId, SuccessFlag
from modules.telemetry.src.taxonomy_telemetry_event import (
    ClassificationResult,
    EnvironmentMetadata,
    FeatureArea,
    RecordingResult,
    TelemetryDraft,
    TelemetryRecord,
)


class ITelemetryClassificationProtocol(ABC):
    """Sync protocol for classifying telemetry events into fixed taxonomy."""

    @abstractmethod
    def classify_event(
        self,
        action_type: ActionName,
        feature_area: FeatureArea | None = None,
    ) -> ClassificationResult:
        """Assign event to fixed taxonomy (feature area, operation type, outcome).

        FR-TLM-002: Feature area covers surfaces like object, scene, render.
        Operation type covers create, update, delete, query, execute.
        Unknown actions resolve to 'other' category; raw names never transmitted.

        Args:
            action_type: The candidate action to classify.
            feature_area: Optional feature area hint.

        Returns:
            ClassificationResult with categorized event.
        """
        ...


class ITelemetryEnrichmentProtocol(ABC):
    """Sync protocol for enriching telemetry events with environment metadata."""

    @abstractmethod
    def get_environment_metadata(self) -> EnvironmentMetadata:
        """Return current environment snapshot.

        FR-TLM-004: Permitted fields are OS family, runtime version,
        Blender version, and application version at major/minor granularity.
        No hostname, username, path, or hardware identifier included.

        Returns:
            EnvironmentMetadata VO with coarse environment context.
        """
        ...


class ITelemetryRecordingProtocol(ABC):
    """Sync protocol for recording anonymous usage events without PII."""

    @abstractmethod
    def record_event(
        self,
        draft: TelemetryDraft,
        consent_active: EnabledFlag,
    ) -> RecordingResult:
        """Capture a single anonymous usage record.

        FR-TLM-001: Nothing recorded unless consent is active.
        PII scrubbing applies at ingestion before buffering.

        Args:
            draft: Fully composed telemetry draft from orchestrator.
            consent_active: Whether telemetry consent is enabled.

        Returns:
            RecordingResult with acknowledgment or rejection reason.
        """
        ...

    @abstractmethod
    def is_enabled(self) -> SuccessFlag:
        """Check if telemetry consent is active."""
        ...


class ITelemetrySessionProtocol(ABC):
    """Sync protocol for managing anonymous telemetry sessions."""

    @abstractmethod
    def get_session_id(self, consent_active: EnabledFlag) -> SessionId | None:
        """Get current session ID or generate fresh one.

        FR-TLM-003: Session ID generated from collision-resistant random source.
        Persists across restarts within rotation window.
        Returns None if consent is inactive.

        Args:
            consent_active: Whether telemetry consent is active.

        Returns:
            Anonymous session identifier or None.
        """
        ...

    @abstractmethod
    def initialize_session(self) -> SuccessFlag:
        """Generate a new anonymous session identifier.

        Called on application startup to create a fresh session.
        The identifier must be completely anonymous and not traceable to a user.
        """
        ...

    @abstractmethod
    def rotate_session(self) -> SessionId:
        """Rotate session, producing fresh identifier with no linkage.

        Returns:
            New session identifier string.
        """
        ...

    @abstractmethod
    def clear_session(self) -> None:
        """Clear session state (e.g., on consent withdrawal)."""
        ...


class ITelemetryTransmissionProtocol(ABC):
    """Port for transmitting already-scrubbed telemetry records."""

    @abstractmethod
    def transmit(self, records: Sequence[TelemetryRecord]) -> bool:
        """Transmit a batch and return whether the boundary acknowledged it."""
        ...
