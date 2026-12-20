"""Agent: Job feature orchestrator.

Composes 5 capabilities into executable flows.
Controls sequence and movement, not business calculation.
"""

from __future__ import annotations

from collections.abc import Callable

from modules.job.src.contract_job_aggregate import IJobAggregate
from modules.job.src.contract_job_protocol import (
    IJobCancellation,
    IJobCapacity,
    IJobCleanup,
    IJobLifecycle,
    IJobMonitor,
)
from modules.job.src.taxonomy_job_constant import (
    CANCELLATION_ALREADY_TERMINAL,
    CANCELLATION_NOT_FOUND,
)
from modules.job.src.taxonomy_job_error import (
    CapacityError,
    InvalidStateTransitionError,
    TaskNotFoundError,
)
from modules.job.src.taxonomy_job_vo import (
    ActiveCount,
    CancellationResult,
    CancelTaskCommand,
    CapacityStatus,
    CleanupSummary,
    CompleteTaskCommand,
    CreateTaskCommand,
    FailTaskCommand,
    JobCapacityStatusRequest,
    JobCleanupRequest,
    JobOperationResult,
    JobPolicy,
    JobStatusSnapshot,
    JobTasksListRequest,
    JobTaskStartRequest,
    JobTaskStatusRequest,
    ProgressUpdateCommand,
)
from modules.shared.src.taxonomy_core_vo import JobId, Timestamp


# ─── Block 1: Module Declaration ───
class JobOrchestrator(IJobAggregate):
    def __init__(
        self,
        lifecycle: IJobLifecycle,
        monitor: IJobMonitor,
        cancellation: IJobCancellation,
        cleanup: IJobCleanup,
        capacity: IJobCapacity,
        policy: JobPolicy,
        clock: Callable[[], Timestamp],
    ) -> None:
        self._lifecycle = lifecycle
        self._monitor = monitor
        self._cancellation = cancellation
        self._cleanup = cleanup
        self._capacity = capacity
        self._policy = policy
        self._clock = clock

    # ─── Block 2: Module Contract ───
    def execute(self, request: object) -> JobOperationResult:
        """Dispatch one job operation by the request VO type (AES402)."""
        if isinstance(request, CreateTaskCommand):
            return self.submit_task(request)
        if isinstance(request, JobTaskStartRequest):
            return self.start_task(request.job_id)
        if isinstance(request, ProgressUpdateCommand):
            return self.update_progress(request)
        if isinstance(request, CompleteTaskCommand):
            return self.complete_task(request)
        if isinstance(request, FailTaskCommand):
            return self.fail_task(request)
        if isinstance(request, CancelTaskCommand):
            return self.cancel_task(request)
        if isinstance(request, JobTaskStatusRequest):
            return self.get_task_status(request.job_id)
        if isinstance(request, JobTasksListRequest):
            return self.list_tasks()
        if isinstance(request, JobCleanupRequest):
            return self.cleanup_expired_tasks()
        if isinstance(request, JobCapacityStatusRequest):
            return self.get_capacity_status()
        raise ValueError(f"Unknown job operation request: {type(request).__name__}")

    def submit_task(self, command: CreateTaskCommand) -> JobStatusSnapshot:
        active = ActiveCount(self._lifecycle.active_count())
        decision = self._capacity.evaluate(active, self._policy)
        if not decision.accepted:
            raise CapacityError(max_active=ActiveCount(decision.limit), current_active=ActiveCount(decision.active))
        return self._lifecycle.create_task(command)

    def start_task(self, job_id: JobId) -> JobStatusSnapshot:
        return self._lifecycle.start_task(job_id)

    def update_progress(self, command: ProgressUpdateCommand) -> JobStatusSnapshot:
        return self._lifecycle.update_progress(command)

    def complete_task(self, command: CompleteTaskCommand) -> JobStatusSnapshot:
        return self._lifecycle.complete_task(command)

    def fail_task(self, command: FailTaskCommand) -> JobStatusSnapshot:
        return self._lifecycle.fail_task(command)

    def cancel_task(self, command: CancelTaskCommand) -> CancellationResult:
        try:
            snapshot = self._lifecycle.get_record(command.job_id)
        except TaskNotFoundError:
            return CancellationResult(
                job_id=command.job_id,
                accepted=False,
                outcome=CANCELLATION_NOT_FOUND,
                message="Task not found",
            )

        decision = self._cancellation.evaluate(command, snapshot.state)
        if not decision.accepted:
            return decision

        try:
            self._lifecycle.apply_cancel(command.job_id, command.reason)
        except TaskNotFoundError:
            return CancellationResult(
                job_id=command.job_id,
                accepted=False,
                outcome=CANCELLATION_NOT_FOUND,
                message="Task not found",
            )
        except InvalidStateTransitionError:
            return CancellationResult(
                job_id=command.job_id,
                accepted=False,
                outcome=CANCELLATION_ALREADY_TERMINAL,
                message="Task reached terminal state before cancellation applied",
            )

        return decision

    def get_task_status(self, job_id: JobId) -> JobStatusSnapshot:
        raw = self._lifecycle.get_record(job_id)
        return self._monitor.project(raw)

    def list_tasks(self) -> tuple[JobStatusSnapshot, ...]:
        """Return a stable read-only view of active and retained tasks."""
        snapshots: dict[str, JobStatusSnapshot] = {}
        for snapshot in (
            *self._lifecycle.list_pending(),
            *self._lifecycle.list_running(),
            *self._lifecycle.list_terminal(),
        ):
            snapshots[str(snapshot.job_id)] = snapshot
        return tuple(snapshots.values())

    def cleanup_expired_tasks(self) -> CleanupSummary:
        now = self._clock()
        terminal = self._lifecycle.list_terminal()
        running = self._lifecycle.list_running()

        decision = self._cleanup.resolve(terminal, running, now, self._policy)
        warnings: list[str] = list(decision.warnings)

        reclaimed = 0
        for job_id in decision.stale_timeout_ids:
            try:
                self._lifecycle.apply_timeout(job_id)
                reclaimed += 1
            except (TaskNotFoundError, InvalidStateTransitionError) as exc:
                warnings.append(f"Skipped stale timeout for {job_id}: {exc}")

        purged = self._lifecycle.delete_records(decision.purge_ids)

        return CleanupSummary(
            purged=int(purged),
            retained=max(0, len(terminal) - int(purged) + int(self._lifecycle.active_count())),
            reclaimed_capacity=reclaimed,
            warnings=tuple(warnings),
        )

    def get_capacity_status(self) -> CapacityStatus:
        active = ActiveCount(self._lifecycle.active_count())
        decision = self._capacity.evaluate(active, self._policy)
        return CapacityStatus(
            active=decision.active,
            limit=decision.limit,
            available=decision.available,
            # ─── Block 3: Module Helpers ───
        )
