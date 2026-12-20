"""Agent: Telemetry feature orchestrator.

Coordinates telemetry event recording, classification, session management,
and enrichment across all capability layers.
"""

from __future__ import annotations

import logging

from modules.shared.src.taxonomy_core_vo import (
    ActionName,
    DurationMs,
    EnabledFlag,
    SessionId,
    SuccessFlag,
)
from modules.telemetry.src.contract_telemetry_aggregate import ITelemetryAggregate
from modules.telemetry.src.contract_telemetry_protocol import (
    ITelemetryClassificationProtocol,
    ITelemetryEnrichmentProtocol,
    ITelemetryRecordingProtocol,
    ITelemetrySessionProtocol,
)
from modules.telemetry.src.taxonomy_telemetry_event import (
    DurationBucket,
    EnvironmentMetadata,
    OutcomeCategory,
    TelemetryActionRequest,
    TelemetryDraft,
    TelemetryEnvironmentRequest,
    TelemetryErrorCategory,
    TelemetryOperationResult,
    TelemetrySessionRequest,
    TelemetryStartupRequest,
    TelemetrySystemErrorRequest,
)

logger = logging.getLogger("blender-arwaky.telemetry")


# ─── Block 1: Module Declaration ───
class TelemetryOrchestrator(ITelemetryAggregate):
    def __init__(
        self,
        recorder: ITelemetryRecordingProtocol,
        classifier: ITelemetryClassificationProtocol,
        session_manager: ITelemetrySessionProtocol,
        enricher: ITelemetryEnrichmentProtocol,
    ) -> None:
        self._recorder = recorder
        self._classifier = classifier
        self._session_manager = session_manager
        self._enricher = enricher

    # ─── Block 2: Module Contract ───
    def execute(self, request: object) -> TelemetryOperationResult:
        """Dispatch one telemetry operation by the request VO type (AES402)."""
        if isinstance(request, TelemetryStartupRequest):
            self.record_startup_event()
            return None
        if isinstance(request, TelemetryActionRequest):
            self.record_action_execution(request.action_name, request.success, request.duration_ms)
            return None
        if isinstance(request, TelemetrySystemErrorRequest):
            self.record_system_error(request.error_category)
            return None
        if isinstance(request, TelemetrySessionRequest):
            if request.initialize:
                self.initialize_session()
                return None
            return self.get_session_id()
        if isinstance(request, TelemetryEnvironmentRequest):
            return self.get_environment_metadata()
        raise ValueError(f"Unknown telemetry operation request: {type(request).__name__}")

    def record_startup_event(self) -> None:
        self._record(ActionName("startup"), OutcomeCategory("success"), None)

    def record_action_execution(
        self,
        action_name: ActionName,
        success: SuccessFlag,
        duration_ms: DurationMs,
    ) -> None:
        outcome = OutcomeCategory("success" if bool(success) else "failure")
        bucket = DurationBucket(float(duration_ms))
        self._record(action_name, outcome, bucket)

    def record_system_error(
        self,
        error_category: TelemetryErrorCategory,
    ) -> None:
        self._record(
            ActionName(str(error_category)),
            OutcomeCategory("error"),
            None,
        )

    def get_session_id(self) -> SessionId | None:
        consent = self._recorder.is_enabled()
        return self._session_manager.get_session_id(EnabledFlag(bool(consent)))

    def initialize_session(self) -> None:
        self._session_manager.initialize_session()

    def get_environment_metadata(self) -> EnvironmentMetadata:
        return self._enricher.get_environment_metadata()

    # ─── Block 3: Module Helpers ───
    def _record(
        self,
        action_type: ActionName,
        outcome: OutcomeCategory,
        duration_bucket: DurationBucket | None,
    ) -> None:
        try:
            consent = self._recorder.is_enabled()
            if not bool(consent):
                return

            session_id = self._session_manager.get_session_id(EnabledFlag(bool(consent)))
            if session_id is None:
                return

            classification = self._classifier.classify_event(action_type)
            draft = TelemetryDraft(
                action_type=action_type,
                classification=classification,
                session_id=session_id,
                outcome_category=outcome,
                duration_bucket=duration_bucket,
            )

            self._recorder.record_event(draft, EnabledFlag(bool(consent)))
        except Exception:
            logger.debug("Telemetry recording skipped due to internal failure")
