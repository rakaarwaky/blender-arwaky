"""Contract: Diagnostics aggregate facade.

Single dispatch entry point over the diagnostics feature. Callers pass one
diagnostics-operation request VO — a union of the operation request VOs
declared in ``taxonomy_diagnostics_vo`` — and ``execute`` returns the
matching result.

The individual operations stay capability seams in
``contract_diagnostics_protocol``; this aggregate is the one entry point
over the diagnostics feature.

Agent implements this aggregate. Surface layers depend on it.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_diagnostics_vo import (
    DiagnosticsOperationRequest,
    DiagnosticsOperationResult,
)


class IDiagnosticsAggregate(ABC):
    """Aggregate facade for diagnostics operations.

    Agent implements this aggregate (DiagnosticsOrchestrator). Surface layers
    depend on it. Provides health composition, metrics collection, audit
    emission, logging, and snapshot retrieval.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_diagnostics_protocol``.
    """

    @abstractmethod
    async def execute(self, request: DiagnosticsOperationRequest) -> DiagnosticsOperationResult:
        """Dispatch one diagnostics operation by the request VO type."""
        ...
