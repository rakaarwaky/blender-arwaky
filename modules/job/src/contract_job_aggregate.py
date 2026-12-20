"""Contract: Job aggregate facade.

Single dispatch entry point over the job feature. Callers pass one
job-operation request VO — a union of the operation request VOs declared in
``taxonomy_job_vo`` — and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_job_protocol``; this aggregate is the one entry point over the
job feature.

Job domain aggregate — facade implemented by Agent, consumed by Surface.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_job_vo import (
    JobOperationRequest,
    JobOperationResult,
)


class IJobAggregate(ABC):
    """Aggregate facade for job operations.

    Agent implements this aggregate (JobOrchestrator). Surface layer depends
    on it. Provides task lifecycle management, progress tracking,
    cancellation, cleanup, and capacity enforcement.

    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_job_protocol``.
    """

    @abstractmethod
    def execute(self, request: JobOperationRequest) -> JobOperationResult:
        """Dispatch one job operation by the request VO type."""
        ...
