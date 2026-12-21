"""Compositor capability executor for FR-Compositor-001 (Input)."""

from __future__ import annotations

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorInputProtocol,
)
from .taxonomy_compositor_constant import ALLOWED_INPUT_NODE_TYPES
from .taxonomy_compositor_event import COMPOSITOR_INPUT_CONFIGURED
from .taxonomy_compositor_vo import (
    CompositorGraphVO,
    CompositorInputRequestVO,
    CompositorMutationVO,
)
from .utility_compositor_code_builder import (
    build_input_code,
    build_input_metadata_code,
    validate_finite_tuple,
    validate_limit,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_graph_vo,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorInputExecutor(ICompositorInputProtocol):
    """Execute FR-Compositor-001 input node and metadata operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_INPUT_NODE_TYPES, "input")
        self._validate_params(request)
        code = build_input_code(request, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_INPUT_CONFIGURED,
            "input",
            mutation,
        )
        return mutation

    async def configure_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure an input node")
        self._validate_params(request)
        code = build_input_code(request, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_INPUT_CONFIGURED,
            "input",
            mutation,
        )
        return mutation

    async def inspect_input_metadata(self, request: CompositorInputRequestVO) -> CompositorGraphVO:
        validate_limit(request.limit)
        code = build_input_metadata_code(request)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        return parse_compositor_graph_vo(raw)

    # ─── Block 3: Module Helpers ───
    def _validate_params(self, request: CompositorInputRequestVO) -> None:
        if request.color is not None:
            if len(request.color) != 4:
                raise ValueError(f"color must have 4 RGBA elements, got {len(request.color)}")
            validate_finite_tuple(request.color, "color")
        if (
            request.frame_start is not None
            and request.frame_end is not None
            and request.frame_start > request.frame_end
        ):
            raise ValueError(f"frame_start ({request.frame_start}) must be <= frame_end ({request.frame_end})")
