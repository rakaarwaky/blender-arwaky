"""Contract: Telemetry aggregate facade.

Single dispatch entry point over the telemetry feature. Callers pass one
telemetry-operation request VO — a union of the operation request VOs
declared in ``taxonomy_telemetry_event`` — and ``execute`` returns the
matching result.

The individual operations stay capability seams in
``contract_telemetry_protocol``; this aggregate is the one entry point over
the telemetry feature.

Agent implements this aggregate. Surface layers depend on it.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.telemetry.src.taxonomy_telemetry_event import (
    TelemetryOperationRequest,
    TelemetryOperationResult,
)


class ITelemetryAggregate(ABC):
    """Aggregate facade for telemetry operations.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_telemetry_protocol``.
    """

    @abstractmethod
    def execute(self, request: TelemetryOperationRequest) -> TelemetryOperationResult:
        """Dispatch one telemetry operation by the request VO type."""
        ...
