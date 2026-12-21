"""Composition root for the Compositor AES feature."""

from __future__ import annotations

from .agent_compositor_orchestrator import CompositorOrchestrator
from .capabilities_compositor_color_executor import CompositorColorExecutor
from .capabilities_compositor_fx_executor import CompositorFxExecutor
from .capabilities_compositor_graph_executor import CompositorGraphExecutor
from .capabilities_compositor_input_executor import CompositorInputExecutor
from .capabilities_compositor_mask_executor import CompositorMaskExecutor
from .capabilities_compositor_output_executor import CompositorOutputExecutor
from .capabilities_compositor_routing_executor import CompositorRoutingExecutor
from .capabilities_compositor_transform_executor import CompositorTransformExecutor
from .contract_compositor_protocol import ICompositorCodeExecutor, ICompositorEventEmitter


class CompositorContainer:
    """Wire all 8 compositor subsystem executors to the Compositor orchestrator."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._orchestrator = CompositorOrchestrator(
            input_protocol=CompositorInputExecutor(code_executor, event_emitter),
            output_protocol=CompositorOutputExecutor(code_executor, event_emitter),
            color_protocol=CompositorColorExecutor(code_executor, event_emitter),
            fx_protocol=CompositorFxExecutor(code_executor, event_emitter),
            mask_protocol=CompositorMaskExecutor(code_executor, event_emitter),
            transform_protocol=CompositorTransformExecutor(code_executor, event_emitter),
            graph_protocol=CompositorGraphExecutor(code_executor, event_emitter),
            routing_protocol=CompositorRoutingExecutor(code_executor, event_emitter),
        )

    @property
    def aggregate(self) -> CompositorOrchestrator:
        return self._orchestrator


def create_compositor_feature(
    code_executor: ICompositorCodeExecutor,
    event_emitter: ICompositorEventEmitter | None = None,
) -> CompositorOrchestrator:
    """Create the fully wired Compositor feature aggregate."""
    return CompositorContainer(code_executor, event_emitter=event_emitter).aggregate
