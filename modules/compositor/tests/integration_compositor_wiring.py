"""Integration tests for CompositorContainer composition root wiring."""

from __future__ import annotations

from modules.compositor.src.agent_compositor_orchestrator import CompositorOrchestrator
from modules.compositor.src.capabilities_compositor_color_executor import CompositorColorExecutor
from modules.compositor.src.capabilities_compositor_fx_executor import CompositorFxExecutor
from modules.compositor.src.capabilities_compositor_graph_executor import CompositorGraphExecutor
from modules.compositor.src.capabilities_compositor_input_executor import CompositorInputExecutor
from modules.compositor.src.capabilities_compositor_mask_executor import CompositorMaskExecutor
from modules.compositor.src.capabilities_compositor_output_executor import CompositorOutputExecutor
from modules.compositor.src.capabilities_compositor_routing_executor import CompositorRoutingExecutor
from modules.compositor.src.capabilities_compositor_transform_executor import CompositorTransformExecutor
from modules.compositor.src.root_compositor_container import CompositorContainer, create_compositor_feature


class DummyGateway:
    async def execute_blender_code(self, code: str) -> dict[str, object]:
        return {"changed": True, "message": code[:20]}


def test_compositor_container_wires_all_8_executors() -> None:
    container = CompositorContainer(DummyGateway())
    agg = container.aggregate
    assert isinstance(agg, CompositorOrchestrator)
    assert isinstance(agg._input, CompositorInputExecutor)
    assert isinstance(agg._output, CompositorOutputExecutor)
    assert isinstance(agg._color, CompositorColorExecutor)
    assert isinstance(agg._fx, CompositorFxExecutor)
    assert isinstance(agg._mask, CompositorMaskExecutor)
    assert isinstance(agg._transform, CompositorTransformExecutor)
    assert isinstance(agg._graph, CompositorGraphExecutor)
    assert isinstance(agg._routing, CompositorRoutingExecutor)


def test_create_compositor_feature_returns_orchestrator() -> None:
    agg = create_compositor_feature(DummyGateway())
    assert isinstance(agg, CompositorOrchestrator)
