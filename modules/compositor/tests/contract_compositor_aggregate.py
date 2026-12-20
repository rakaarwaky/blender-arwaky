"""Contract tests for Compositor AES aggregate and subsystem protocols."""

from __future__ import annotations

import inspect

from modules.compositor.src.agent_compositor_orchestrator import CompositorOrchestrator
from modules.compositor.src.contract_compositor_aggregate import ICompositorAggregate
from modules.compositor.src.contract_compositor_protocol import (
    ICompositorColorProtocol,
    ICompositorFxProtocol,
    ICompositorGraphProtocol,
    ICompositorInputProtocol,
    ICompositorMaskProtocol,
    ICompositorOutputProtocol,
    ICompositorRoutingProtocol,
    ICompositorTransformProtocol,
)


def test_compositor_orchestrator_implements_aggregate_contract() -> None:
    assert issubclass(CompositorOrchestrator, ICompositorAggregate)
    assert not inspect.isabstract(CompositorOrchestrator)


def test_compositor_aggregate_declares_all_8_subsystem_protocols() -> None:
    abstract_methods = set(ICompositorAggregate.__abstractmethods__)
    expected = {
        "create_input_node",
        "configure_input_node",
        "inspect_input_metadata",
        "configure_output_file",
        "configure_viewer",
        "set_frames_cache",
        "create_color_node",
        "configure_color_node",
        "create_fx_node",
        "configure_fx_node",
        "create_mask_data",
        "create_matte_node",
        "configure_matte_node",
        "create_transform_node",
        "configure_transform_node",
        "inspect_nodes",
        "configure",
        "set_link",
        "manage_compositor_effect",
        "instantiate_node_group",
        "create_routing_node",
        "configure_routing_node",
        "execute",
    }
    assert expected.issubset(abstract_methods)


def test_all_8_protocols_are_abstract_interfaces() -> None:
    protocols = (
        ICompositorInputProtocol,
        ICompositorOutputProtocol,
        ICompositorColorProtocol,
        ICompositorFxProtocol,
        ICompositorMaskProtocol,
        ICompositorTransformProtocol,
        ICompositorGraphProtocol,
        ICompositorRoutingProtocol,
    )
    for proto in protocols:
        assert inspect.isabstract(proto)
