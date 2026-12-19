"""Diagnostics domain contracts (ABC based, merged).

Merged from:
  - contract_audit_emission_protocol (FR-DIA-003: Audit log emission)
  - contract_health_composition_protocol (health status composition)
  - contract_logging_policy_protocol (FR-DIA-004: diagnostic logging policy)
  - contract_metrics_collection_protocol (FR-DIA-002: performance metrics collection)
  - contract_snapshot_provision_protocol (FR-DIA-005: provide diagnostics snapshot)
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_diagnostics_vo import (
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


class IAuditEmissionProtocol(ABC):
    """Contract protocol for audit log emission.

    FR-DIA-003: Audit log emission with security classification,
    tamper evidence, structured context, and delivery guarantees.
    """

    @abstractmethod
    async def emit_audit_event(
        self,
        request: AuditEventRequestVO,
    ) -> AuditRecordVO:
        """Emit an audit event for security-relevant operations."""
        ...


class IHealthCompositionProtocol(ABC):
    """Contract protocol for health status composition."""

    @abstractmethod
    async def compose_health(
        self,
        request: HealthCompositionRequestVO,
    ) -> HealthDetailsVO:
        """Compose health status across all registered subsystem probes."""
        ...

    @abstractmethod
    async def get_health(self) -> HealthDetailsVO | None:
        """Return cached or freshly composed health state for snapshots."""
        ...


class ILoggingPolicyProtocol(ABC):
    """Contract protocol for diagnostic logging policy.

    FR-DIA-004: Diagnostic logging policy enforcing level filtering,
    structured output formatting, secret redaction, and log rotation.
    """

    @abstractmethod
    async def log_record(
        self,
        request: LogRecordRequestVO,
    ) -> LogResultVO:
        """Process and output a structured log record."""
        ...

    @abstractmethod
    async def set_min_level(self, level: str) -> None:
        """Set the minimum logging severity level threshold."""
        ...


class IMetricsCollectionProtocol(ABC):
    """Contract protocol for performance metrics collection.

    FR-DIA-002: Performance metrics collection capturing latency,
    throughput, error rates, and resource utilization counters.
    """

    @abstractmethod
    async def collect_metrics_snapshot(
        self,
        sample: MetricsSampleVO,
    ) -> MetricsSnapshotVO:
        """Collect and record a performance metrics sample."""
        ...


class ISnapshotProvisionProtocol(ABC):
    """Protocol for providing diagnostics snapshots to CLI/MCP consumers."""

    @abstractmethod
    async def get_snapshot(
        self,
        request: SnapshotRequestVO,
    ) -> DiagnosticsSnapshotVO:
        """Serve one canonical point-in-time diagnostics snapshot.

        FR-DIA-005: CLI/MCP consume snapshots — never probe subsystems or compute health themselves.
        """
        ...
