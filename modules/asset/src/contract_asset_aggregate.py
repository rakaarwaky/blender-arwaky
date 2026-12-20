"""Contract: Asset aggregate facade.

Single dispatch entry point over the asset feature. Callers pass one
asset-operation request VO — a union of the operation request VOs declared
in ``taxonomy_asset_vo`` — and ``execute`` returns the matching result.

The individual operations stay capability seams in
``contract_asset_protocol``; this aggregate is the one entry point over
the asset feature.

Implemented by Agent layer (AssetOrchestrator). Surface layer depends on it.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from modules.asset.src.taxonomy_asset_vo import (
    AssetOperationRequest,
    AssetOperationResult,
)


class IAssetAggregate(ABC):
    """Aggregate facade for the asset feature.

    Surface layer delegates all asset operations through this interface.
    Keep exactly one ``execute`` method; per-operation signatures live in
    the capability protocols in ``contract_asset_protocol``.
    """

    @abstractmethod
    async def execute(self, request: AssetOperationRequest) -> AssetOperationResult:
        """Dispatch one asset operation by the request VO type."""
        ...
