"""VSE domain contract: 7 subsystem protocol interfaces (FR-Vse-001..007)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_vse_vo import (
    SequenceMutationVO,
    SequenceStateVO,
    VseEffectRequestVO,
    VseProxyRequestVO,
    VseRetimingRequestVO,
    VseTextRequestVO,
    VseTimelineRequestVO,
)


class IVseStripProtocol(ABC):
    """FR-Vse-001: Strip & channel inspection, creation, removal, and configuration."""

    @abstractmethod
    async def inspect(self, limit: int = 100) -> SequenceStateVO: ...

    @abstractmethod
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
    ) -> SequenceMutationVO: ...

    @abstractmethod
    async def remove_strip(self, strip_name: str) -> SequenceMutationVO: ...

    @abstractmethod
    async def configure_channel(
        self,
        channel: int,
        *,
        channel_name: str | None = None,
        lock: bool | None = None,
        mute: bool | None = None,
        strip_name: str | None = None,
    ) -> SequenceMutationVO: ...


class IVseTimelineProtocol(ABC):
    """FR-Vse-002: Timeline editing, cuts, slips, swaps, gaps, and meta-strips."""

    @abstractmethod
    async def edit_timeline(self, request: VseTimelineRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def manage_meta_strip(self, request: VseTimelineRequestVO) -> SequenceMutationVO: ...


class IVseEffectProtocol(ABC):
    """FR-Vse-003: Transition/effect strips, strip modifiers, and fades."""

    @abstractmethod
    async def add_effect_strip(self, request: VseEffectRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def configure_strip_modifier(self, request: VseEffectRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def apply_fades(self, request: VseEffectRequestVO) -> SequenceMutationVO: ...


class IVseRetimingProtocol(ABC):
    """FR-Vse-004: Non-linear strip retiming keys, speed segments, and freeze frames."""

    @abstractmethod
    async def configure_retiming(self, request: VseRetimingRequestVO) -> SequenceMutationVO: ...


class IVseTextProtocol(ABC):
    """FR-Vse-005: Text overlay strips, typography, alignment, and subtitle export."""

    @abstractmethod
    async def create_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def configure_text_strip(self, request: VseTextRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def export_subtitles(self, output_path: str) -> SequenceMutationVO: ...


class IVseProxyProtocol(ABC):
    """FR-Vse-006: VSE strip proxies, timecode indices, and sequencer cache."""

    @abstractmethod
    async def configure_proxies(self, request: VseProxyRequestVO) -> SequenceMutationVO: ...

    @abstractmethod
    async def rebuild_proxies(self, strip_name: str) -> SequenceMutationVO: ...

    @abstractmethod
    async def refresh_sequencer(self, request: VseProxyRequestVO | None = None) -> SequenceMutationVO: ...


class IVseRenderProtocol(ABC):
    """FR-Vse-007: VSE timeline rendering and render size matching."""

    @abstractmethod
    async def render(
        self,
        output_path: str,
        frame_start: int | None = None,
        frame_end: int | None = None,
    ) -> SequenceMutationVO: ...

    @abstractmethod
    async def match_render_size(self, strip_name: str | None = None) -> SequenceMutationVO: ...
