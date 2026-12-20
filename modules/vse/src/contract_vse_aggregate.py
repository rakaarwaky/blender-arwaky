"""VSE domain contract: unified multi-protocol aggregate (FR-Vse-001..007).

Agent implements this aggregate.
Surface layers depend on this facade.
"""

from __future__ import annotations

from .contract_vse_protocol import (
    IVseEffectProtocol,
    IVseProxyProtocol,
    IVseRenderProtocol,
    IVseRetimingProtocol,
    IVseStripProtocol,
    IVseTextProtocol,
    IVseTimelineProtocol,
)
from .taxonomy_vse_vo import (
    SequenceMutationVO,
    SequenceStateVO,
    SequenceStripVO,
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseTextRequestVO,
    VseTimelineRequestVO,
)


class IVseAggregate(
    IVseStripProtocol,
    IVseTimelineProtocol,
    IVseEffectProtocol,
    IVseRetimingProtocol,
    IVseTextProtocol,
    IVseProxyProtocol,
    IVseRenderProtocol,
):
    """Facade for all seven VSE subsystem protocols."""


# Aggregate-level aliases: canonical request/result VOs exposed at the facade.
VseStripRequest = SequenceStateVO
VseTimelineEditRequest = VseTimelineRequestVO
VseMetaStripRequest = VseTimelineRequestVO
VseEffectStripRequest = VseEffectRequestVO
VseModifierRequest = VseEffectRequestVO
VseFadeRequest = VseEffectRequestVO
VseRetimingConfigRequest = VseRetimingRequestVO
VseTextStripRequest = VseTextRequestVO
VseSubtitleExportRequest = VseTextRequestVO
VseProxyConfigRequest = VseProxyRequestVO
VseSequencerRefreshRequest = VseProxyRequestVO
VseRenderRequest = SequenceMutationVO
