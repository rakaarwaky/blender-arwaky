"""Agent: Texturing orchestrator.

Pure orchestration layer implementing ITexturingAggregate by delegating
across the six texturing subsystem protocols with zero direct I/O.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

from .contract_texturing_aggregate import ITexturingAggregate
from .contract_texturing_protocol import (
    ITexturingImageProtocol,
    ITexturingPaintProtocol,
    ITexturingProceduralProtocol,
    ITexturingUdimProtocol,
    ITexturingVertexPaintProtocol,
    ITexturingWeightPaintProtocol,
)
from .taxonomy_texturing_vo import (
    ImageManagementRequestVO,
    ImageStateVO,
    ProceduralTextureRequestVO,
    TexturePaintRequestVO,
    TexturingMutationVO,
    UdimTileRequestVO,
    VertexPaintRequestVO,
    WeightPaintRequestVO,
)


class TexturingOrchestrator(ITexturingAggregate):
    """Coordinates texturing operations across image, paint, vertex, weight, procedural, and UDIM capabilities."""

    def __init__(
        self,
        *,
        image: ITexturingImageProtocol,
        paint: ITexturingPaintProtocol,
        vertex_paint: ITexturingVertexPaintProtocol,
        weight_paint: ITexturingWeightPaintProtocol,
        procedural: ITexturingProceduralProtocol,
        udim: ITexturingUdimProtocol,
    ) -> None:
        self._image = image
        self._paint = paint
        self._vertex_paint = vertex_paint
        self._weight_paint = weight_paint
        self._procedural = procedural
        self._udim = udim

    async def create_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        return await self._image.create_image(request)

    async def open_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        return await self._image.open_image(request)

    async def resize_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        return await self._image.resize_image(request)

    async def reload_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        return await self._image.reload_image(request)

    async def transform_image(self, request: ImageManagementRequestVO) -> ImageStateVO:
        return await self._image.transform_image(request)

    async def add_paint_slot(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        return await self._paint.add_paint_slot(request)

    async def apply_texture_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        return await self._paint.apply_texture_paint(request)

    async def project_image_paint(self, request: TexturePaintRequestVO) -> TexturingMutationVO:
        return await self._paint.project_image_paint(request)

    async def set_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        return await self._vertex_paint.set_vertex_color(request)

    async def smooth_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        return await self._vertex_paint.smooth_vertex_color(request)

    async def bake_vertex_dirt(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        return await self._vertex_paint.bake_vertex_dirt(request)

    async def adjust_vertex_color(self, request: VertexPaintRequestVO) -> TexturingMutationVO:
        return await self._vertex_paint.adjust_vertex_color(request)

    async def set_weight(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        return await self._weight_paint.set_weight(request)

    async def apply_weight_gradient(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        return await self._weight_paint.apply_weight_gradient(request)

    async def assign_weights_from_bones(self, request: WeightPaintRequestVO) -> TexturingMutationVO:
        return await self._weight_paint.assign_weights_from_bones(request)

    async def create_texture(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO:
        return await self._procedural.create_texture(request)

    async def configure_texture_nodes(self, request: ProceduralTextureRequestVO) -> TexturingMutationVO:
        return await self._procedural.configure_texture_nodes(request)

    async def add_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        return await self._udim.add_udim_tile(request)

    async def remove_udim_tile(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        return await self._udim.remove_udim_tile(request)

    async def manage_render_slot(self, request: UdimTileRequestVO) -> TexturingMutationVO:
        return await self._udim.manage_render_slot(request)

    async def execute(self, action: str, params: dict[str, object]) -> dict[str, object]:
        """Dispatch a canonical texturing action by name.

        String-action dispatch lives here (not in the CLI/MCP surface layer) because it
        is the canonical texturing entry point used by both `CliActionRouter._execute_texturing`
        and `McpContainer._McpRoutingAdapter.route_tool_call`. Removing this would force
        each surface to duplicate the VO-construction logic — see Simplicity finding #11
        which prefers the surface layer instead, but that refactor is out of scope for PR 5.
        """
        raw: dict[str, Any] = dict(params)
        if action in {"create_image", "open_image", "resize_image", "reload_image", "transform_image"}:
            req = ImageManagementRequestVO(
                name=str(raw.get("name", "")),
                filepath=str(raw["filepath"]) if raw.get("filepath") is not None else None,
                width=int(raw.get("width", 1024)),
                height=int(raw.get("height", 1024)),
                color_space=str(raw.get("color_space", "sRGB")),
                operation=str(raw.get("operation", "CREATE")),
            )
            result = await getattr(self, action)(req)
            return asdict(result)
        if action in {"add_paint_slot", "apply_texture_paint", "project_image_paint"}:
            color_raw = raw.get("color", (1.0, 1.0, 1.0, 1.0))
            color = tuple(float(c) for c in color_raw)
            pts_raw = raw.get("stroke_points", ())
            pts = tuple((float(p[0]), float(p[1]), float(p[2])) for p in pts_raw)
            req_paint = TexturePaintRequestVO(
                object_name=str(raw.get("object_name", "")),
                slot_type=str(raw.get("slot_type", "BASE_COLOR")),
                width=int(raw.get("width", 1024)),
                height=int(raw.get("height", 1024)),
                color=(color[0], color[1], color[2], color[3]),
                stroke_points=pts,
                image_name=str(raw["image_name"]) if raw.get("image_name") is not None else None,
            )
            result = await getattr(self, action)(req_paint)
            return asdict(result)
        if action in {"set_vertex_color", "smooth_vertex_color", "bake_vertex_dirt", "adjust_vertex_color"}:
            color_raw = raw.get("color", (1.0, 1.0, 1.0, 1.0))
            color = tuple(float(c) for c in color_raw)
            req_vtx = VertexPaintRequestVO(
                object_name=str(raw.get("object_name", "")),
                layer_name=str(raw.get("layer_name", "Attribute")),
                operation=str(raw.get("operation", "SET")),
                color=(color[0], color[1], color[2], color[3]),
                blur_strength=float(raw.get("blur_strength", 0.5)),
                dirt_angle=float(raw.get("dirt_angle", 180.0)),
                hue=float(raw.get("hue", 0.5)),
                saturation=float(raw.get("saturation", 1.0)),
                value=float(raw.get("value", 1.0)),
            )
            result = await getattr(self, action)(req_vtx)
            return asdict(result)
        if action in {"set_weight", "apply_weight_gradient", "assign_weights_from_bones"}:
            grad_raw = raw.get("gradient_points", ())
            grad = tuple((float(p[0]), float(p[1])) for p in grad_raw)
            req_wt = WeightPaintRequestVO(
                object_name=str(raw.get("object_name", "")),
                vertex_group=str(raw.get("vertex_group", "")),
                weight=float(raw.get("weight", 1.0)),
                operation=str(raw.get("operation", "SET")),
                gradient_points=grad,
                mode=str(raw.get("mode", "AUTOMATIC")),
            )
            result = await getattr(self, action)(req_wt)
            return asdict(result)
        if action in {"create_texture", "configure_texture_nodes"}:
            req_proc = ProceduralTextureRequestVO(
                texture_name=str(raw.get("texture_name", "")),
                texture_type=str(raw.get("texture_type", "NOISE")),
                node_specs=tuple(dict(s) for s in raw.get("node_specs", ())),
                parameters=dict(raw.get("parameters", {})),
            )
            result = await getattr(self, action)(req_proc)
            return asdict(result)
        if action in {"add_udim_tile", "remove_udim_tile", "manage_render_slot"}:
            req_udim = UdimTileRequestVO(
                image_name=str(raw.get("image_name", "")),
                tile_number=int(raw.get("tile_number", 1001)),
                width=int(raw.get("width", 1024)),
                height=int(raw.get("height", 1024)),
                slot_index=int(raw.get("slot_index", 0)),
                operation=str(raw.get("operation", "ADD")),
            )
            result = await getattr(self, action)(req_udim)
            return asdict(result)
        raise ValueError(f"Unsupported texturing action: {action}")
