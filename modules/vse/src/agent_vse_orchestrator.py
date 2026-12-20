"""VSE agent orchestrator implementing the seven-subsystem IVseAggregate."""

from __future__ import annotations

from .contract_vse_aggregate import IVseAggregate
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
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseTextRequestVO,
    VseTimelineRequestVO,
)


# ─── Block 1: Module Declaration ───
class VseOrchestrator(IVseAggregate):
    """Coordinate all seven VSE subsystems without owning transport or job storage."""

    def __init__(
        self,
        strip: IVseStripProtocol,
        timeline: IVseTimelineProtocol,
        effect: IVseEffectProtocol,
        retiming: IVseRetimingProtocol,
        text: IVseTextProtocol,
        proxy: IVseProxyProtocol,
        sequence_render: IVseRenderProtocol,
    ) -> None:
        self._strip = strip
        self._timeline = timeline
        self._effect = effect
        self._retiming = retiming
        self._text = text
        self._proxy = proxy
        self._sequence_render = sequence_render

    # ─── Block 2: Module Contract ───
    async def inspect(self, limit: int = 100) -> SequenceStateVO:
        return await self._strip.inspect(limit)

    async def create_strip(
        self,
        strip_type: str,
        strip_name: str,
        filepath: str | None,
        channel: int,
        frame_start: int,
        frame_end: int | None = None,
        *,
        scene_name: str | None = None,
        mask_name: str | None = None,
    ) -> SequenceMutationVO:
        return await self._strip.create_strip(
            strip_type,
            strip_name,
            filepath,
            channel,
            frame_start,
            frame_end,
            scene_name=scene_name,
            mask_name=mask_name,
        )

    async def remove_strip(self, strip_name: str) -> SequenceMutationVO:
        return await self._strip.remove_strip(strip_name)

    async def configure_channel(
        self,
        channel: int,
        *,
        channel_name: str | None = None,
        lock: bool | None = None,
        mute: bool | None = None,
        strip_name: str | None = None,
    ) -> SequenceMutationVO:
        return await self._strip.configure_channel(
            channel,
            channel_name=channel_name,
            lock=lock,
            mute=mute,
            strip_name=strip_name,
        )

    async def edit_timeline(self, request: VseTimelineRequestVO) -> SequenceMutationVO:
        return await self._timeline.edit_timeline(request)

    async def manage_meta_strip(self, request: VseTimelineRequestVO) -> SequenceMutationVO:
        return await self._timeline.manage_meta_strip(request)

    async def add_effect_strip(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        return await self._effect.add_effect_strip(request)

    async def configure_strip_modifier(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        return await self._effect.configure_strip_modifier(request)

    async def apply_fades(self, request: VseEffectRequestVO) -> SequenceMutationVO:
        return await self._effect.apply_fades(request)

    async def configure_retiming(self, request: VseRetimingRequestVO) -> SequenceMutationVO:
        return await self._retiming.configure_retiming(request)

    async def create_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO:
        return await self._text.create_text_strip(request)

    async def configure_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO:
        return await self._text.configure_text_strip(request)

    async def export_subtitles(self, output_path: str) -> SequenceMutationVO:
        return await self._text.export_subtitles(output_path)

    async def configure_proxies(self, request: VseProxyRequestVO) -> SequenceMutationVO:
        return await self._proxy.configure_proxies(request)

    async def rebuild_proxies(self, strip_name: str) -> SequenceMutationVO:
        return await self._proxy.rebuild_proxies(strip_name)

    async def refresh_sequencer(self, request: VseProxyRequestVO | None = None) -> SequenceMutationVO:
        return await self._proxy.refresh_sequencer(request)

    async def render(
        self,
        output_path: str,
        frame_start: int | None = None,
        frame_end: int | None = None,
    ) -> SequenceMutationVO:
        return await self._sequence_render.render(output_path, frame_start, frame_end)

    async def match_render_size(self, strip_name: str | None = None) -> SequenceMutationVO:
        # ─── Block 3: Module Helpers ───
        return await self._sequence_render.match_render_size(strip_name)
