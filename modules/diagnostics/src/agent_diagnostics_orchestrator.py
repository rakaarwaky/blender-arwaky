"""Diagnostics feature orchestrator implementing IDiagnosticsAggregate.

Coordinates health composition, metrics collection, audit emission,
structured logging policy, and snapshot provision through 5 separate
capabilities (FR-DIA-001..005).

Orchestration only — delegates all business logic to capabilities
via protocol interfaces.
"""

from __future__ import annotations

import logging

from modules.diagnostics.src.contract_diagnostics_aggregate import (
    IDiagnosticsAggregate,
)
from modules.diagnostics.src.contract_diagnostics_protocol import (
    IAuditEmissionProtocol,
    IHealthCompositionProtocol,
    ILoggingPolicyProtocol,
    IMetricsCollectionProtocol,
    ISnapshotProvisionProtocol,
)
from modules.diagnostics.src.taxonomy_diagnostics_vo import (
    AuditEventRequestVO,
    AuditRecordVO,
    DiagnosticsSnapshotVO,
    HealthCompositionRequestVO,
    HealthDetailsVO,
    LogRecordRequestVO,
    LogResultVO,
    MetricsSampleVO,
    MetricsSnapshotVO,
    SnapshotRequestVO,
)

logger = logging.getLogger("BlenderMCPServer")


class DiagnosticsOrchestrator(IDiagnosticsAggregate):
    """Orchestrates diagnostics operations across all subsystems.

    Provides a unified facade for health composition, metrics collection,
    audit emission, structured logging, and snapshot provision.
    Delegates to 5 capabilities (FR-DIA-001..005) via contract protocols.
    """

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        health_composer: IHealthCompositionProtocol,
        metrics_collector: IMetricsCollectionProtocol,
        audit_emitter: IAuditEmissionProtocol,
        logging_policy: ILoggingPolicyProtocol,
        snapshot_provisioner: ISnapshotProvisionProtocol,
    ) -> None:
        self._health_composer = health_composer
        self._metrics_collector = metrics_collector
        self._audit_emitter = audit_emitter
        self._logging_policy = logging_policy
        self._snapshot_provisioner = snapshot_provisioner

    # ─── Block 2: Module Contract ───
    async def execute(self, request: object) -> object:
        """Dispatch one diagnostics operation by the request VO type (AES402)."""
        if isinstance(request, HealthCompositionRequestVO):
            return await self.compose_health(request)
        if isinstance(request, MetricsSampleVO):
            return await self.collect_metrics_snapshot(request)
        if isinstance(request, AuditEventRequestVO):
            return await self.emit_audit_event(request)
        if isinstance(request, LogRecordRequestVO):
            return await self.log_record(request)
        if isinstance(request, SnapshotRequestVO):
            return await self.get_snapshot(request)
        raise ValueError(f"Unknown diagnostics operation request: {type(request).__name__}")

    async def compose_health(
        self,
        request: HealthCompositionRequestVO,
    ) -> HealthDetailsVO:
        """Compose system health from all subsystems."""
        logger.debug("Composing system health")
        return await self._health_composer.compose_health(request)

    async def collect_metrics_snapshot(
        self,
        sample: MetricsSampleVO,
    ) -> MetricsSnapshotVO:
        """Collect operational metrics from all features."""
        logger.debug("Collecting metrics snapshot")
        return await self._metrics_collector.collect_metrics_snapshot(sample)

    async def emit_audit_event(
        self,
        request: AuditEventRequestVO,
    ) -> AuditRecordVO:
        """Emit an immutable audit record for security-relevant activity."""
        logger.debug("Emitting audit event category=%s", request.category)
        return await self._audit_emitter.emit_audit_event(request)

    async def log_record(
        self,
        request: LogRecordRequestVO,
    ) -> LogResultVO:
        """Write sanitized structured log entry."""
        logger.debug("Logging record source=%s", request.source_feature)
        return await self._logging_policy.log_record(request)

    async def get_snapshot(
        self,
        request: SnapshotRequestVO,
    ) -> DiagnosticsSnapshotVO:
        """Provide a point-in-time diagnostics snapshot."""
        logger.debug("Getting diagnostics snapshot detail=%s", request.detail_level)
        return await self._snapshot_provisioner.get_snapshot(request)

    # ─── Block 3: Module Helpers ───
    def __repr__(self) -> str:
        return f"DiagnosticsOrchestrator(health={self._health_composer is not None})"
