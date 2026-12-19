"""Asset search wave feature implementation.

Implements IWaveFeatureProtocol for the asset search domain.
The actual search implementation is AssetSearchHandler.
"""

from __future__ import annotations

from modules.shared.src.common.contract_wave_feature_protocol import IWaveFeatureProtocol
from modules.shared.src.common.taxonomy_core_vo import ObjectName


# ─── Block 1: Module Declaration ───
class AssetSearchWaveFeature(IWaveFeatureProtocol):
    """Marker capability binding the asset search domain to the wave-feature contract."""

    _taxonomy_type = ObjectName

    # ─── Block 2: Module Contract ───

    # ─── Block 3: Module Helpers ───
