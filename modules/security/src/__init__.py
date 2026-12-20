"""Security domain — taxonomy types and contracts.

Provides Value Objects, Entities, Events, Errors, Constants,
5 individual Protocol interfaces, and Aggregate facade for all 5 security operations per the Security FRD.
"""

from . import (
    taxonomy_security_constant,
    taxonomy_security_error,
    taxonomy_security_event,
    taxonomy_security_vo,
)
from .contract_security_operate_aggregate import ISecurityOperateAggregate
from .contract_security_protocol import (
    IEmitAuditProtocol,
    IExtractArchiveProtocol,
    IRedactSensitiveProtocol,
    IValidateCodeProtocol,
    IValidatePathProtocol,
)

__all__ = [
    "IEmitAuditProtocol",
    "IExtractArchiveProtocol",
    "IRedactSensitiveProtocol",
    "ISecurityOperateAggregate",
    "IValidateCodeProtocol",
    "IValidatePathProtocol",
    "taxonomy_security_constant",
    "taxonomy_security_error",
    "taxonomy_security_event",
    "taxonomy_security_vo",
]
