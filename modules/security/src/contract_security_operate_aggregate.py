"""Security domain contract: security operate aggregate (ABC).

Agent implements this aggregate. Surface layers depend on it.
Facade for all 5 security operations: path, archive, code, redaction, audit.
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

# One security operation request: the union of the 5 operation VOs.
SecurityOperationRequest = (
    PathValidationVO
    | ArchiveExtractionVO
    | CodeValidationVO
    | RedactionVO
    | SecurityAuditEventVO
)


class ISecurityOperateAggregate(ABC):
    """Security feature facade.

    Single dispatch entry point: callers pass one security-operation request VO
    and receive the matching operation result. The individual operations stay
    capability seams in ``contract_security_protocol``; this aggregate is the
    one entry point over the security feature.
    """

    @abstractmethod
    async def execute(
        self, request: SecurityOperationRequest
    ) -> PathValidationVO | ArchiveExtractionVO | CodeValidationVO | RedactionVO | SecurityAuditEventVO:
        """Dispatch one security operation by the request VO type and return its result."""
        ...
