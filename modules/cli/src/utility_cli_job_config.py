"""Utility for CLI job and config actions.

Holds the control-flow for job task management and config get/set so the
surface file remains presentation-only (AES406).
"""

from __future__ import annotations

import json
from typing import Any

from modules.job.src.taxonomy_job_vo import (
    CancellationReason,
    CancelTaskCommand,
    CorrelationId,
    CreateTaskCommand,
    JobId,
    OperationType,
    TaskMetadata,
)


def execute_job_action(
    job_service: Any,
    action_name: str,
    params: dict[str, object],
) -> dict[str, object]:
    """Route job actions through the injected job service."""
    from dataclasses import asdict

    if action_name == "submit_task":
        operation_type = str(params.get("operation_type", "")).strip()
        if not operation_type:
            raise ValueError("operation_type is required")
        raw_metadata = params.get("metadata")
        metadata = None
        if raw_metadata is not None:
            if not isinstance(raw_metadata, dict):
                raise ValueError("metadata must be an object")
            metadata = TaskMetadata({str(key): str(value) for key, value in raw_metadata.items()})
        correlation = str(params.get("correlation_id", "")).strip()
        result = job_service.submit_task(
            CreateTaskCommand(
                operation_type=OperationType(operation_type),
                correlation_id=CorrelationId(correlation) if correlation else None,
                metadata=metadata,
            )
        )
        return asdict(result)

    if action_name == "list_tasks":
        snapshots = job_service.list_tasks()
        return {"tasks": [asdict(snapshot) for snapshot in snapshots], "count": len(snapshots)}

    if action_name == "get_capacity_status":
        return asdict(job_service.get_capacity_status())

    task_id = JobId(str(params.get("task_id", "")))
    if not str(task_id).strip():
        raise ValueError("task_id is required")
    if action_name == "get_task_status":
        return asdict(job_service.get_task_status(task_id))
    command = CancelTaskCommand(
        job_id=task_id,
        reason=CancellationReason(str(params.get("reason", "CLI cancellation"))),
    )
    result = job_service.cancel_task(command)
    if not result.accepted and result.outcome == "NOT_FOUND":
        raise LookupError(f"Task not found: {task_id}")
    return asdict(result)


def execute_config_action(
    config_service: Any,
    action_name: str,
    params: dict[str, object],
) -> dict[str, object]:
    """Route config get/set actions through the injected config service."""
    if action_name == "get_config":
        key = str(params.get("key", ""))
        if key:
            value = config_service.get(key)
            return {"key": key, "value": config_service.redact_dict({key: value}).get(key)}
        return {"settings": config_service.redact_dict(config_service.get_snapshot().to_dict())}

    key = str(params.get("key", ""))
    if not key:
        raise ValueError("key is required")
    raw_value = params.get("value")
    if isinstance(raw_value, str):
        try:
            value = json.loads(raw_value)
        except json.JSONDecodeError:
            value = raw_value
    else:
        value = raw_value
    snapshot = config_service.set_config(key, value)
    return {"key": key, "value": config_service.redact_dict({key: snapshot.get(key)}).get(key)}
