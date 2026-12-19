"""Telemetry wave feature protocol implementation.

Implements IWaveFeatureProtocol for telemetry domain.
This is a marker protocol - the actual transmission is handled by TelemetryTransmissionCapability.
"""

from __future__ import annotations

from modules.shared.src.common.contract_wave_feature_protocol import IWaveFeatureProtocol
from modules.shared.src.common.taxonomy_core_vo import ObjectName


# ─── Block 1: Module Declaration ───
class TelemetryWaveFeature(IWaveFeatureProtocol):
    """Marker capability binding the telemetry domain to the wave-feature contract."""

    _taxonomy_type = ObjectName

    # ─── Block 2: Module Contract ───

    # ─── Block 3: Module Helpers ───

