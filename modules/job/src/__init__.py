"""Job domain — contracts, taxonomy, and shared types."""

from .contract_job_aggregate import IJobAggregate
from .contract_job_monitor_protocol import IJobMonitor
from .contract_job_protocol import (
    IJobCancellation,
    IJobCapacity,
    IJobCleanup,
    IJobEventPublisher,
    IJobLifecycle,
    IJobSchedulerProtocol,
)
from .taxonomy_job_constant import (
    JOB_STATE_CANCELLED,
    JOB_STATE_COMPLETED,
    JOB_STATE_FAILED,
    JOB_STATE_PENDING,
    JOB_STATE_RUNNING,
    JOB_STATE_TIMED_OUT,
)
from .taxonomy_job_error import JobValidationError
from .taxonomy_job_event import JobEvent

__all__ = [
    "IJobAggregate",
    "IJobCancellation",
    "IJobCapacity",
    "IJobCleanup",
    "IJobEventPublisher",
    "IJobLifecycle",
    "IJobMonitor",
    "IJobSchedulerProtocol",
    "JOB_STATE_CANCELLED",
    "JOB_STATE_COMPLETED",
    "JOB_STATE_FAILED",
    "JOB_STATE_PENDING",
    "JOB_STATE_RUNNING",
    "JOB_STATE_TIMED_OUT",
    "JobEvent",
    "JobValidationError",
]
