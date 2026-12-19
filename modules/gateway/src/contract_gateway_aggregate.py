"""Gateway domain contract: aggregate facade for gateway feature."""

from __future__ import annotations

from abc import ABC

from modules.gateway.src.contract_gateway_protocol import IGatewayCapabilitySeam
from modules.gateway.src.taxonomy_gateway_constant import DEFAULT_PROTOCOL_VERSION


class IGatewayAggregate(IGatewayCapabilitySeam, ABC):
    """Public gateway facade consumed by surfaces and composed by root.

    Single entry point over the gateway feature. The aggregate inherits the
    gateway capability seam; implementations are provided by
    ``GatewayOrchestrator``.
    """

    PROTOCOL_VERSION = DEFAULT_PROTOCOL_VERSION
