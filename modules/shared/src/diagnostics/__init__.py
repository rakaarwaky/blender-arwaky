"""Diagnostics domain — contracts (protocols + aggregate) for cross-feature use."""

from .contract_audit_emission_protocol import IAuditEmissionProtocol
from .contract_diagnostics_aggregate import IDiagnosticsAggregate
from .contract_health_composition_protocol import IHealthCompositionProtocol
from .contract_logging_policy_protocol import ILoggingPolicyProtocol
from .contract_metrics_collection_protocol import IMetricsCollectionProtocol
from .contract_snapshot_provision_protocol import ISnapshotProvisionProtocol
from .taxonomy_diagnostics_vo import (
    AuditEventRequestVO,
    AuditRecordVO,
    AuditSummaryVO,
    DiagnosticsConfigVO,
    DiagnosticsSnapshotVO,
    HealthCompositionRequestVO,
    HealthDetailsVO,
    LatencySummaryVO,
    LogRecordRequestVO,
    LogResultVO,
    MetricsSampleVO,
    MetricsSnapshotVO,
    SnapshotRequestVO,
    SubsystemHealthVO,
)

__all__ = [
    "AuditEventRequestVO",
    "IAuditEmissionProtocol",
    "AuditRecordVO",
    "AuditSummaryVO",
    "DiagnosticsConfigVO",
    "DiagnosticsSnapshotVO",
    "IHealthCompositionProtocol",
    "HealthCompositionRequestVO",
    "HealthDetailsVO",
    "IDiagnosticsAggregate",
    "LatencySummaryVO",
    "LogRecordRequestVO",
    "LogResultVO",
    "ILoggingPolicyProtocol",
    "IMetricsCollectionProtocol",
    "MetricsSampleVO",
    "MetricsSnapshotVO",
    "ISnapshotProvisionProtocol",
    "SnapshotRequestVO",
    "SubsystemHealthVO",
]
