"""Job domain — merged protocol contracts.

Merged from:
- contract_job_cancellation_protocol (FR-JOB-003: Cancel a task)
- contract_job_capacity_protocol (FR-JOB-005: Enforce background capacity)
- contract_job_cleanup_protocol (FR-JOB-004: Automatic task record cleanup)
- contract_job_event_protocol (FR-JOB-006: Job event publisher)
- contract_job_lifecycle_protocol (FR-JOB-001: Track and update task lifecycle)
- contract_job_monitor_protocol (FR-JOB-002: Monitor task status)
- contract_job_protocol (FR-JOB-005: Coordinate large downloads as background jobs)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.shared.src.taxonomy_core_vo import AssetId, JobId, JobState, ProviderName, Timestamp

from .taxonomy_job_event import JobEvent
from .taxonomy_job_vo import (
    ActiveCount,
    CancellationReason,
    CancellationResult,
    CancelTaskCommand,
    CapacityDecision,
    CleanupDecision,
    CompleteTaskCommand,
    CreateTaskCommand,
    DeletedCount,
    FailTaskCommand,
    JobPolicy,
    JobStatusSnapshot,
    ProgressUpdateCommand,
)


class IJobCancellation(ABC):
    @abstractmethod
    def evaluate(self, command: CancelTaskCommand, current_state: JobState) -> CancellationResult: ...


class IJobCapacity(ABC):
    @abstractmethod
    def evaluate(self, active_count: ActiveCount, policy: JobPolicy) -> CapacityDecision: ...


class IJobCleanup(ABC):
    @abstractmethod
    def resolve(
        self,
        terminal: tuple[JobStatusSnapshot, ...],
        running: tuple[JobStatusSnapshot, ...],
        now: Timestamp,
        policy: JobPolicy,
    ) -> CleanupDecision: ...


class IJobEventPublisher(ABC):
    """Publish job domain events to subscribers."""

    @abstractmethod
    def emit(self, event: JobEvent) -> None:
        """Emit a job event to all interested subscribers.

        Implementations may log, forward to an external bus, or buffer.
        Subscriber exceptions are isolated and never propagate outward.
        """
        ...


class IJobLifecycle(ABC):
    @abstractmethod
    def create_task(self, command: CreateTaskCommand) -> JobStatusSnapshot: ...
    @abstractmethod
    def start_task(self, job_id: JobId) -> JobStatusSnapshot: ...
    @abstractmethod
    def update_progress(self, command: ProgressUpdateCommand) -> JobStatusSnapshot: ...
    @abstractmethod
    def complete_task(self, command: CompleteTaskCommand) -> JobStatusSnapshot: ...
    @abstractmethod
    def fail_task(self, command: FailTaskCommand) -> JobStatusSnapshot: ...
    @abstractmethod
    def apply_cancel(self, job_id: JobId, reason: CancellationReason | None) -> JobStatusSnapshot: ...
    @abstractmethod
    def apply_timeout(self, job_id: JobId) -> JobStatusSnapshot: ...
    @abstractmethod
    def get_record(self, job_id: JobId) -> JobStatusSnapshot: ...
    @abstractmethod
    def list_pending(self) -> tuple[JobStatusSnapshot, ...]: ...

    @abstractmethod
    def list_terminal(self) -> tuple[JobStatusSnapshot, ...]: ...

    @abstractmethod
    def list_running(self) -> tuple[JobStatusSnapshot, ...]: ...
    @abstractmethod
    def delete_records(self, job_ids: tuple[JobId, ...]) -> DeletedCount: ...
    @abstractmethod
    def active_count(self) -> ActiveCount: ...


class IJobMonitor(ABC):
    @abstractmethod
    def project(self, snapshot: JobStatusSnapshot) -> JobStatusSnapshot: ...


class IJobSchedulerProtocol(ABC):
    """Protocol for submitting background download jobs.

    Capability uses this to delegate large download coordination
    to the job subsystem.
    """

    @abstractmethod
    async def submit_download(
        self,
        provider: ProviderName,
        asset_id: AssetId,
        cache_path: str,
    ) -> str:
        """Submit a download task for background execution.

        Returns a task reference string.
        """
        ...
