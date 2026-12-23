"""Compositor agent orchestrator implementing ICompositorAggregate across 8 subsystems."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from .contract_compositor_aggregate import ICompositorAggregate
from .contract_compositor_protocol import (
    ICompositorColorProtocol,
    ICompositorFxProtocol,
    ICompositorGraphProtocol,
    ICompositorInputProtocol,
    ICompositorMaskProtocol,
    ICompositorOutputProtocol,
    ICompositorRoutingProtocol,
    ICompositorTransformProtocol,
)
from .taxonomy_compositor_vo import (
    CompositorColorRequestVO,
    CompositorFxRequestVO,
    CompositorGraphRequestVO,
    CompositorGraphVO,
    CompositorInputRequestVO,
    CompositorMaskRequestVO,
    CompositorMutationVO,
    CompositorOutputRequestVO,
    CompositorRequestVO,
    CompositorResponseVO,
    CompositorRoutingRequestVO,
    CompositorTransformRequestVO,
)


# ─── Block 1: Module Declaration ───
class CompositorOrchestrator(ICompositorAggregate):
    """Coordinate all 8 compositor subsystems without owning transport."""

    def __init__(
        self,
        input_protocol: ICompositorInputProtocol,
        output_protocol: ICompositorOutputProtocol,
        color_protocol: ICompositorColorProtocol,
        fx_protocol: ICompositorFxProtocol,
        mask_protocol: ICompositorMaskProtocol,
        transform_protocol: ICompositorTransformProtocol,
        graph_protocol: ICompositorGraphProtocol,
        routing_protocol: ICompositorRoutingProtocol,
    ) -> None:
        self._input = input_protocol
        self._output = output_protocol
        self._color = color_protocol
        self._fx = fx_protocol
        self._mask = mask_protocol
        self._transform = transform_protocol
        self._graph = graph_protocol
        self._routing = routing_protocol

    # ─── Block 2: Module Contract ───
    async def create_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        return await self._input.create_input_node(request)

    async def configure_input_node(self, request: CompositorInputRequestVO) -> CompositorMutationVO:
        return await self._input.configure_input_node(request)

    async def inspect_input_metadata(self, request: CompositorInputRequestVO) -> CompositorGraphVO:
        return await self._input.inspect_input_metadata(request)

    async def configure_output_file(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        return await self._output.configure_output_file(request)

    async def configure_viewer(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        return await self._output.configure_viewer(request)

    async def set_frames_cache(self, request: CompositorOutputRequestVO) -> CompositorMutationVO:
        return await self._output.set_frames_cache(request)

    async def create_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        return await self._color.create_color_node(request)

    async def configure_color_node(self, request: CompositorColorRequestVO) -> CompositorMutationVO:
        return await self._color.configure_color_node(request)

    async def create_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        return await self._fx.create_fx_node(request)

    async def configure_fx_node(self, request: CompositorFxRequestVO) -> CompositorMutationVO:
        return await self._fx.configure_fx_node(request)

    async def create_mask_data(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        return await self._mask.create_mask_data(request)

    async def create_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        return await self._mask.create_matte_node(request)

    async def configure_matte_node(self, request: CompositorMaskRequestVO) -> CompositorMutationVO:
        return await self._mask.configure_matte_node(request)

    async def create_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO:
        return await self._transform.create_transform_node(request)

    async def configure_transform_node(self, request: CompositorTransformRequestVO) -> CompositorMutationVO:
        return await self._transform.configure_transform_node(request)

    async def inspect_nodes(
        self,
        request: CompositorGraphRequestVO | int = 100,
    ) -> CompositorGraphVO:
        resolved = CompositorGraphRequestVO(operation="inspect", limit=request) if isinstance(request, int) else request
        return await self._graph.inspect_nodes(resolved)

    async def configure(self, request: CompositorGraphRequestVO | bool) -> CompositorMutationVO:
        resolved = (
            CompositorGraphRequestVO(operation="configure", use_nodes=request) if isinstance(request, bool) else request
        )
        return await self._graph.configure(resolved)

    async def set_link(
        self,
        request: CompositorGraphRequestVO | str,
        from_socket: str = "",
        to_node: str = "",
        to_socket: str = "",
    ) -> CompositorMutationVO:
        resolved = (
            CompositorGraphRequestVO(
                operation="set_link",
                from_node=request,
                from_socket=from_socket,
                to_node=to_node,
                to_socket=to_socket,
            )
            if isinstance(request, str)
            else request
        )
        return await self._graph.set_link(resolved)

    async def manage_compositor_effect(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        return await self._graph.manage_compositor_effect(request)

    async def instantiate_node_group(self, request: CompositorGraphRequestVO) -> CompositorMutationVO:
        return await self._graph.instantiate_node_group(request)

    async def create_generic_node(self, node_type: str, node_name: str | None = None) -> CompositorMutationVO:
        """Create any allow-listed compositor node by bl_idname."""
        return await self._graph.create_generic_node(node_type, node_name)

    async def create_node(self, node_type: str, node_name: str | None = None) -> CompositorMutationVO:
        """Create any allow-listed compositor node (legacy create_compositor_node support)."""
        return await self.create_generic_node(node_type, node_name)

    async def create_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        return await self._routing.create_routing_node(request)

    async def configure_routing_node(self, request: CompositorRoutingRequestVO) -> CompositorMutationVO:
        return await self._routing.configure_routing_node(request)

    async def execute(self, request: CompositorRequestVO) -> CompositorResponseVO:
        """Dispatch a typed compositor request VO to its owning subsystem."""
        handlers: dict[type[object], Callable[[object], Awaitable[CompositorResponseVO]]] = {
            CompositorInputRequestVO: self._execute_input,
            CompositorOutputRequestVO: self._execute_output,
            CompositorColorRequestVO: self._execute_color,
            CompositorFxRequestVO: self._execute_fx,
            CompositorMaskRequestVO: self._execute_mask,
            CompositorTransformRequestVO: self._execute_transform,
            CompositorGraphRequestVO: self._execute_graph,
            CompositorRoutingRequestVO: self._execute_routing,
        }
        handler = handlers.get(type(request))
        if handler is None:
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        return await handler(request)

    # ─── Block 3: Module Helpers ───
    async def _execute_input(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorInputRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "inspect_metadata":
            return await self.inspect_input_metadata(request)
        if request.operation == "configure":
            return await self.configure_input_node(request)
        if request.operation == "create":
            return await self.create_input_node(request)
        raise ValueError(f"Unsupported CompositorInputRequestVO operation: {request.operation}")

    async def _execute_output(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorOutputRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "configure_viewer":
            return await self.configure_viewer(request)
        if request.operation == "set_frames_cache":
            return await self.set_frames_cache(request)
        if request.operation == "configure_output_file":
            return await self.configure_output_file(request)
        raise ValueError(f"Unsupported CompositorOutputRequestVO operation: {request.operation}")

    async def _execute_color(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorColorRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "configure":
            return await self.configure_color_node(request)
        if request.operation == "create":
            return await self.create_color_node(request)
        raise ValueError(f"Unsupported CompositorColorRequestVO operation: {request.operation}")

    async def _execute_fx(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorFxRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "configure":
            return await self.configure_fx_node(request)
        if request.operation == "create":
            return await self.create_fx_node(request)
        raise ValueError(f"Unsupported CompositorFxRequestVO operation: {request.operation}")

    async def _execute_mask(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorMaskRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "create_mask_data":
            return await self.create_mask_data(request)
        if request.operation == "configure":
            return await self.configure_matte_node(request)
        if request.operation == "create_matte_node":
            return await self.create_matte_node(request)
        raise ValueError(f"Unsupported CompositorMaskRequestVO operation: {request.operation}")

    async def _execute_transform(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorTransformRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "configure":
            return await self.configure_transform_node(request)
        if request.operation == "create":
            return await self.create_transform_node(request)
        raise ValueError(f"Unsupported CompositorTransformRequestVO operation: {request.operation}")

    async def _execute_graph(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorGraphRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        dispatch: dict[str, Callable[[], Awaitable[CompositorResponseVO]]] = {
            "inspect": lambda: self.inspect_nodes(request),
            "configure": lambda: self.configure(request),
            "set_link": lambda: self.set_link(request),
            "manage_effect": lambda: self.manage_compositor_effect(request),
            "instantiate_group": lambda: self.instantiate_node_group(request),
            "create_node": lambda: self.create_node(str(request.node_type or ""), request.node_name),
        }
        fn = dispatch.get(request.operation)
        if fn is None:
            raise ValueError(f"Unsupported CompositorGraphRequestVO operation: {request.operation}")
        return await fn()

    async def _execute_routing(self, request: object) -> CompositorResponseVO:
        if not isinstance(request, CompositorRoutingRequestVO):
            raise ValueError(f"Unsupported compositor request type: {type(request).__name__}")
        if request.operation == "configure":
            return await self.configure_routing_node(request)
        if request.operation == "create":
            return await self.create_routing_node(request)
        raise ValueError(f"Unsupported CompositorRoutingRequestVO operation: {request.operation}")
