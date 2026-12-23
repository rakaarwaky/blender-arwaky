"""Compositor domain contract: protocol interfaces (ABCs).

8 subsystem protocols mirroring FR-Compositor-001..008.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol

from .taxonomy_compositor_event import CompositorDomainEvent
from .taxonomy_compositor_vo import (
    CompositorColorRequestVO,
    CompositorFxRequestVO,
    CompositorGraphRequestVO,
    CompositorGraphVO,
    CompositorInputRequestVO,
    CompositorMaskRequestVO,
    CompositorMutationVO,
    CompositorOutputRequestVO,
    CompositorRoutingRequestVO,
    CompositorTransformRequestVO,
)


class ICompositorCodeExecutor(Protocol):
    """Structural protocol for executing Blender Python code."""

    async def execute_blender_code(self, code: str) -> object: ...


class ICompositorEventEmitter(Protocol):
    """Structural protocol for emitting compositor domain events."""

    async def emit(self, event: CompositorDomainEvent) -> None: ...


class ICompositorInputProtocol(ABC):
    """FR-Compositor-001: input source nodes and metadata readers."""

    @abstractmethod
    async def create_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def inspect_input_metadata(self, request: CompositorInputRequestVO) -> CompositorGraphVO: ...


class ICompositorOutputProtocol(ABC):
    """FR-Compositor-002: output destinations, viewer, and frames cache."""

    @abstractmethod
    async def configure_output_file(self, request: CompositorOutputRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_viewer(self, request: CompositorOutputRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def set_frames_cache(self, request: CompositorOutputRequestVO) -> CompositorMutationVO: ...


class ICompositorColorProtocol(ABC):
    """FR-Compositor-003: color grading, tone mapping, and color space conversion."""

    @abstractmethod
    async def create_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO: ...


class ICompositorFxProtocol(ABC):
    """FR-Compositor-004: post-processing filter, blur, glare, denoise, stylization."""

    @abstractmethod
    async def create_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO: ...


class ICompositorMaskProtocol(ABC):
    """FR-Compositor-005: mask data blocks and matte/keying/Cryptomatte nodes."""

    @abstractmethod
    async def create_mask_data(self, request: CompositorMaskRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def create_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO: ...


class ICompositorTransformProtocol(ABC):
    """FR-Compositor-006: spatial distortion, transform, crop, and tracking nodes."""

    @abstractmethod
    async def create_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO: ...


class ICompositorGraphProtocol(ABC):
    """FR-Compositor-007: node graph lifecycle, linking, effects, and node groups."""

    @abstractmethod
    async def inspect_nodes(self, request: CompositorGraphRequestVO) -> CompositorGraphVO: ...

    @abstractmethod
    async def configure(self, request: CompositorGraphRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def set_link(self, request: CompositorGraphRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def manage_compositor_effect(self, request: CompositorGraphRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def instantiate_node_group(self, request: CompositorGraphRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def create_generic_node(self, node_type: str, node_name: str | None = None) -> CompositorMutationVO: ...


class ICompositorRoutingProtocol(ABC):
    """FR-Compositor-008: flow-control, view switching, and vector/tracking routing."""

    @abstractmethod
    async def create_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO: ...

    @abstractmethod
    async def configure_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO: ...
