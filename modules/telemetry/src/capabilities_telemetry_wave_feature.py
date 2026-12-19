"""Telemetry wave feature protocol implementation.

Implements IWaveFeatureProtocol for telemetry domain.
This is a marker protocol - the actual transmission is handled by TelemetryTransmissionCapability.
"""

from __future__ import annotations

from modules.shared.src.common.contract_wave_feature_protocol import IWaveFeatureProtocol


# ─── Block 1: Module Declaration ───
class TelemetryWaveFeature(IWaveFeatureProtocol):
    # ─── Block 2: Module Contract ───
    pass

    # ─── Block 3: Module Helpers ───

