"""Security domain — merged protocol contracts.

Merged from:
- contract_emit_audit_protocol.py (FR-SEC-005: Emit Security Audit Events)
- contract_extract_archive_protocol.py (FR-SEC-002: Safely Extract Archive)
- contract_redact_sensitive_protocol.py (FR-SEC-004: Redact Sensitive Values)
- contract_validate_code_protocol.py (FR-SEC-003: Validate Untrusted Code)
- contract_validate_path_protocol.py (FR-SEC-001: Validate File Path Access)

Capability implements these protocols. The Agent layer depends on them.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_security_vo import (
    ArchiveExtractionVO,
    CodeValidationVO,
    PathValidationVO,
    RedactionVO,
    SecurityAuditEventVO,
)


class IEmitAuditProtocol(ABC):
    """Protocol interface for emitting structured security audit events."""

    @abstractmethod
    async def emit_audit(self, event: SecurityAuditEventVO) -> SecurityAuditEventVO:
        """Emit a structured security audit event for violations and policy activity."""
        ...


class IExtractArchiveProtocol(ABC):
    """Protocol interface for validating archive extraction safety."""

    @abstractmethod
    async def validate_extraction(self, request: ArchiveExtractionVO) -> ArchiveExtractionVO:
        """Validate and guard archive extraction against safety policy."""
        ...


class IRedactSensitiveProtocol(ABC):
    """Protocol interface for detecting and redacting sensitive values."""

    @abstractmethod
    async def redact(self, request: RedactionVO) -> RedactionVO:
        """Detect and redact sensitive values from text or structured data."""
        ...


class IValidateCodeProtocol(ABC):
    """Protocol interface for validating untrusted code before execution."""

    @abstractmethod
    async def validate_code(self, request: CodeValidationVO) -> CodeValidationVO:
        """Validate untrusted code using static analysis and blocked construct policy."""
        ...


class IValidatePathProtocol(ABC):
    """Protocol interface for validating filesystem path access."""

    @abstractmethod
    async def validate_path(self, request: PathValidationVO) -> PathValidationVO:
        """Validate whether a filesystem path is allowed for the requested access mode."""
        ...
