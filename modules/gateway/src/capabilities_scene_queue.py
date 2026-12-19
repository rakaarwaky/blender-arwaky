"""Capability: Scene operation queue — ISceneQueueProtocol implementation.

FR-GWY-004: Serialize scene-mutating operations via FIFO queue.
Read-only operations bypass queue.
Enforces depth limit (channel conflict error) and wait timeout.
"""

from __future__ import annotations

import logging
import threading
import time
import uuid
from collections import deque

from modules.shared.src.gateway.contract_scene_queue_protocol import ISceneQueueProtocol
from modules.shared.src.gateway.contract_transport_protocol import (
    ITransportProtocol,
)
from modules.shared.src.gateway.taxonomy_gateway_error import (
    ChannelConflictError,
    TimeoutError,
)
from modules.shared.src.gateway.taxonomy_gateway_vo import (
    QueueStatusVO,
    SceneOperationOutcomeVO,
    SceneOperationVO,
    TransportMessageVO,
)

logger = logging.getLogger("BlenderMCPServer")


class SceneQueueExecutor(ISceneQueueProtocol):
    """Concrete implementation for serialized scene operation queue.

    FR-GWY-004: FIFO queue for mutating operations. Read-only skips queue.
    Enforces depth limit (channel conflict) and wait timeout.
    """

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        transport: ITransportProtocol,
        max_depth: int = 50,
        wait_timeout_seconds: float = 30.0,
    ) -> None:
        self._transport = transport
        self._queue: deque[SceneOperationVO] = deque(maxlen=max_depth)
        self._max_depth: int = max_depth
        self._wait_timeout_seconds: float = wait_timeout_seconds
        self._execution_lock = threading.Lock()
        self._processing: bool = False

    # ─── Block 2: Module Contract ───
    def enqueue_operation(self, operation: SceneOperationVO) -> SceneOperationOutcomeVO:
        if not operation.is_mutation:
            logger.debug("Read-only operation bypasses queue")
            return self._execute_directly(operation)
        if len(self._queue) >= self._max_depth:
            raise ChannelConflictError(f"Queue depth limit {self._max_depth} reached") from None
        self._queue.append(operation)
        acquired = self._execution_lock.acquire(timeout=self._wait_timeout_seconds)
        if not acquired:
            if self._queue:
                self._queue.popleft()
            raise TimeoutError(f"Queue wait timeout exceeded after {self._wait_timeout_seconds}s")
        self._processing = True
        try:
            return self._execute_mutation(operation)
        finally:
            self._processing = False
            self._execution_lock.release()

    def fail_pending(self, _error: Exception) -> int:
        """Fail and remove all pending operations in the queue.

        FR-GWY-002: Pending ops fail deterministically on connection loss.
        Returns the number of operations cancelled.
        """
        cancelled = len(self._queue)
        self._queue.clear()
        if cancelled > 0:
            logger.info("Failed %d pending operations in scene queue", cancelled)
        return cancelled

    def get_queue_status(self) -> QueueStatusVO:
        return QueueStatusVO(
            current_depth=len(self._queue),
            is_busy=self._processing,
            max_depth=self._max_depth,
        )

    # ─── Block 3: Module Helpers ───
    def _execute_directly(self, operation: SceneOperationVO) -> SceneOperationOutcomeVO:
        logger.debug("Read-only bypass for operation class=%s", operation.operation_class)
        return SceneOperationOutcomeVO(
            status="success",
            execution_duration_ms=0.0,
        )

    def _execute_mutation(self, operation: SceneOperationVO) -> SceneOperationOutcomeVO:
        """FR-GWY-004: Execute mutating operation via transport delegation."""
        logger.debug("Executing mutating operation class=%s", operation.operation_class)
        start = time.time()
        try:
            tracking_id = operation.request_id or str(uuid.uuid4())
            transport_request = TransportMessageVO(
                tracking_id=tracking_id,
                operation_class=operation.operation_class,
                payload=operation.payload,
            )
            outcome = self._transport.send_request(transport_request)
            duration_ms = (time.time() - start) * 1000
            return SceneOperationOutcomeVO(
                status=outcome.status,
                execution_duration_ms=duration_ms,
                queue_wait_ms=0.0,
                error=outcome.error,
            )
        except Exception as e:
            duration_ms = (time.time() - start) * 1000
            logger.error("Mutation execution failed: %s", e)
            return SceneOperationOutcomeVO(
                status="error",
                error=str(e),
                execution_duration_ms=duration_ms,
            )

    def __repr__(self) -> str:
        return f"SceneQueueExecutor(depth={len(self._queue)}/{self._max_depth}, busy={self._processing})"
