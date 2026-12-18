"""Capability: Job event publisher (logging adapter).

Implements IJobEventPublisher. This is an external-adaptation capability,
not a utility, because it implements a contract and performs I/O via logging.
"""

from __future__ import annotations

import logging

from modules.shared.src.job.contract_job_event_protocol import IJobEventPublisher as IJobEventPublisherProtocol
from modules.shared.src.job.taxonomy_job_event import JobEvent


# ─── Block 1: Module Declaration ───
class JobLoggingEventPublisher(IJobEventPublisherProtocol):
    def __init__(self, logger_name: str = "BlenderMCPServer") -> None:
        self._logger = logging.getLogger(logger_name)

    # ─── Block 2: Module Contract ───
    def emit(self, event: JobEvent) -> None:
        self._logger.info(
            "Job event: %s job=%s state=%s op=%s",
            event.event_type,
            event.job_id,
            event.state_after,
            event.operation_type,
        )

# ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return "<JobLoggingEventPublisher>"
