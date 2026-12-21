"""Compositor capability executor for FR-Compositor-006 (Transform)."""

from __future__ import annotations

from dataclasses import replace

from .contract_compositor_protocol import (
    ICompositorCodeExecutor,
    ICompositorEventEmitter,
    ICompositorTransformProtocol,
)
from .taxonomy_compositor_constant import (
    ALLOWED_FILTER_MODES,
    ALLOWED_RELATIVE_TO_PIXEL_DATA_TYPES,
    ALLOWED_RELATIVE_TO_PIXEL_REF_DIMS,
    ALLOWED_TRANSFORM_NODE_TYPES,
)
from .taxonomy_compositor_event import COMPOSITOR_TRANSFORM_CONFIGURED
from .taxonomy_compositor_vo import CompositorMutationVO, CompositorTransformRequestVO
from .utility_compositor_code_builder import (
    build_transform_code,
    validate_finite,
    validate_node_type,
)
from .utility_compositor_result_parser import (
    emit_compositor_event,
    execute_compositor_code,
    parse_compositor_mutation_vo,
)


# ─── Block 1: Module Declaration ───
class CompositorTransformExecutor(ICompositorTransformProtocol):
    """Execute FR-Compositor-006 transform, crop, lens distortion, and tracking operations."""

    def __init__(
        self,
        code_executor: ICompositorCodeExecutor,
        event_emitter: ICompositorEventEmitter | None = None,
    ) -> None:
        self._code_executor = code_executor
        self._event_emitter = event_emitter

    # ─── Block 2: Module Contract ───
    async def create_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO:
        validate_node_type(request.node_type, ALLOWED_TRANSFORM_NODE_TYPES, "transform")
        normalized = self._validate_and_normalize(request)
        if normalized.scale_y is not None and normalized.node_type != "CompositorNodeScale":
            raise ValueError(f"scale_y is only supported on CompositorNodeScale, got {normalized.node_type}")
        code = build_transform_code(normalized, create=True)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_TRANSFORM_CONFIGURED,
            "transform",
            mutation,
        )
        return mutation

    async def configure_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO:
        if not request.node_name:
            raise ValueError("node_name is required to configure a transform node")
        normalized = self._validate_and_normalize(request)
        code = build_transform_code(normalized, create=False)
        raw = await execute_compositor_code(self._code_executor.execute_blender_code, code)
        mutation = parse_compositor_mutation_vo(raw)
        await emit_compositor_event(
            self._event_emitter.emit if self._event_emitter else None,
            COMPOSITOR_TRANSFORM_CONFIGURED,
            "transform",
            mutation,
        )
        return mutation

    # ─── Block 3: Module Helpers ───
    def _validate_and_normalize(self, request: CompositorTransformRequestVO) -> CompositorTransformRequestVO:
        for field_name, val in (
            ("translate_x", request.translate_x),
            ("translate_y", request.translate_y),
            ("angle", request.angle),
            ("scale_x", request.scale_x),
            ("scale_y", request.scale_y),
            ("min_x", request.min_x),
            ("max_x", request.max_x),
            ("min_y", request.min_y),
            ("max_y", request.max_y),
        ):
            if val is not None:
                validate_finite(val, field_name)
        if request.scale_x is not None and float(request.scale_x) == 0.0:
            raise ValueError("scale_x must be non-zero")
        if request.scale_y is not None and float(request.scale_y) == 0.0:
            raise ValueError("scale_y must be non-zero")
        if request.min_x is not None and request.max_x is not None and request.min_x >= request.max_x:
            raise ValueError("Crop bounds require min_x < max_x")
        if request.min_y is not None and request.max_y is not None and request.min_y >= request.max_y:
            raise ValueError("Crop bounds require min_y < max_y")
        filter_type = request.filter_type
        if filter_type is not None:
            filter_type = str(filter_type).upper()
            if filter_type not in ALLOWED_FILTER_MODES:
                raise ValueError(
                    f"Unsupported filter_type: {request.filter_type}. Allowed: {sorted(ALLOWED_FILTER_MODES)}"
                )
        data_type = request.data_type
        if data_type is not None:
            data_type = str(data_type).upper()
            if data_type not in ALLOWED_RELATIVE_TO_PIXEL_DATA_TYPES:
                raise ValueError(
                    f"Unsupported data_type: {request.data_type}. Allowed: {sorted(ALLOWED_RELATIVE_TO_PIXEL_DATA_TYPES)}"
                )
        reference_dimension = request.reference_dimension
        if reference_dimension is not None:
            reference_dimension = str(reference_dimension).upper()
            if reference_dimension not in ALLOWED_RELATIVE_TO_PIXEL_REF_DIMS:
                raise ValueError(
                    f"Unsupported reference_dimension: {request.reference_dimension}. Allowed: {sorted(ALLOWED_RELATIVE_TO_PIXEL_REF_DIMS)}"
                )
        return replace(
            request,
            filter_type=filter_type,
            data_type=data_type,
            reference_dimension=reference_dimension,
        )
