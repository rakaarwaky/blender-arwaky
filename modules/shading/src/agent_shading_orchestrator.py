"""Shading domain agent orchestrator implementing IShadingAggregate."""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from typing import Any

from modules.shading.src.contract_shading_aggregate import IShadingAggregate
from modules.shading.src.contract_shading_protocol import (
    IShadingGraphProtocol,
    IShadingLightLinkingProtocol,
    IShadingMaterialProtocol,
    IShadingSlotProtocol,
    IShadingSurfaceProtocol,
)
from modules.shading.src.taxonomy_shading_vo import (
    LightLinkingRequestVO,
    MaterialManagementRequestVO,
    MaterialSlotRequestVO,
    MaterialStateVO,
    ShaderGraphRequestVO,
    ShaderGraphStateVO,
    ShadingMutationVO,
    ShadingOperationRequest,
    ShadingOperationResult,
    SurfaceBsdfRequestVO,
)

logger = logging.getLogger("BlenderMCPServer")


class ShadingOrchestrator(IShadingAggregate):
    """Orchestrates shading operations across 5 capability protocols."""

    # ─── Block 1: Module Declaration ───
    def __init__(
        self,
        material_cap: IShadingMaterialProtocol,
        slot_cap: IShadingSlotProtocol,
        graph_cap: IShadingGraphProtocol,
        surface_cap: IShadingSurfaceProtocol,
        light_linking_cap: IShadingLightLinkingProtocol,
    ) -> None:
        self._material = material_cap
        self._slot = slot_cap
        self._graph = graph_cap
        self._surface = surface_cap
        self._light_linking = light_linking_cap

    # ─── Block 2: Module Contract ───
    async def execute(self, request: ShadingOperationRequest) -> ShadingOperationResult:
        """Dispatch one shading operation by request VO type."""
        handlers: dict[type[object], Callable[[Any], Awaitable[ShadingOperationResult]]] = {
            MaterialManagementRequestVO: self._dispatch_material_management,
            MaterialSlotRequestVO: self._dispatch_material_slot,
            ShaderGraphRequestVO: self._dispatch_shader_graph,
            SurfaceBsdfRequestVO: self._dispatch_surface_bsdf,
            LightLinkingRequestVO: self._dispatch_light_linking,
        }
        handler = handlers.get(type(request))
        if handler is None:
            raise ValueError(f"Unknown shading operation request: {type(request).__name__}")
        return await handler(request)

    async def create_material(self, material_name: str) -> ShadingMutationVO:
        return await self._material.create_material(material_name)

    async def duplicate_material(self, source_name: str, material_name: str) -> ShadingMutationVO:
        return await self._material.duplicate_material(source_name, material_name)

    async def delete_material(self, material_name: str) -> ShadingMutationVO:
        return await self._material.delete_material(material_name)

    async def list_materials(self, limit: int = 100) -> MaterialStateVO:
        return await self._material.list_materials(limit)

    async def set_material(
        self,
        object_name: str,
        material_name: str,
        slot_index: int = 0,
    ) -> ShadingMutationVO:
        return await self._slot.set_material(object_name, material_name, slot_index)

    async def add_material_slot(
        self,
        object_name: str,
        material_name: str | None = None,
    ) -> ShadingMutationVO:
        return await self._slot.add_material_slot(object_name, material_name)

    async def assign_material_to_faces(
        self,
        object_name: str,
        material_name: str,
        face_indices: tuple[int, ...],
        slot_index: int | None = None,
    ) -> ShadingMutationVO:
        return await self._slot.assign_material_to_faces(object_name, material_name, face_indices, slot_index)

    async def get_shader_graph(self, material_name: str, limit: int = 100) -> ShaderGraphStateVO:
        return await self._graph.get_shader_graph(material_name, limit)

    async def add_shader_node(
        self,
        material_name: str,
        node_type: str,
        node_name: str | None = None,
    ) -> ShadingMutationVO:
        return await self._graph.add_shader_node(material_name, node_type, node_name)

    async def link_shader_nodes(
        self,
        material_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> ShadingMutationVO:
        return await self._graph.link_shader_nodes(material_name, from_node, from_socket, to_node, to_socket)

    async def remove_shader_node(self, material_name: str, node_name: str) -> ShadingMutationVO:
        return await self._graph.remove_shader_node(material_name, node_name)

    async def configure_principled_bsdf(
        self,
        material_name: str,
        base_color: tuple[float, float, float, float] | None = None,
        metallic: float | None = None,
        roughness: float | None = None,
        ior: float | None = None,
        transmission_weight: float | None = None,
    ) -> ShadingMutationVO:
        return await self._surface.configure_principled_bsdf(
            material_name,
            base_color=base_color,
            metallic=metallic,
            roughness=roughness,
            ior=ior,
            transmission_weight=transmission_weight,
        )

    async def set_emission_shader(
        self,
        material_name: str,
        emission_color: tuple[float, float, float, float] | None = None,
        emission_strength: float | None = None,
    ) -> ShadingMutationVO:
        return await self._surface.set_emission_shader(
            material_name,
            emission_color=emission_color,
            emission_strength=emission_strength,
        )

    async def set_light_linking(
        self,
        light_name: str,
        target_name: str,
        role: str = "RECEIVER",
        link_state: str = "INCLUDE",
    ) -> ShadingMutationVO:
        return await self._light_linking.set_light_linking(light_name, target_name, role=role, link_state=link_state)

    async def get_light_linking(self, light_name: str) -> ShadingMutationVO:
        return await self._light_linking.get_light_linking(light_name)

    # ─── Block 3: Module Helpers ───
    async def _dispatch_material_management(self, req: MaterialManagementRequestVO) -> ShadingOperationResult:
        if req.operation == "create_material":
            return await self.create_material(req.material_name)
        if req.operation == "duplicate_material":
            if req.source_name is None:
                raise ValueError("source_name is required for duplicate_material")
            return await self.duplicate_material(req.source_name, req.material_name)
        if req.operation == "delete_material":
            return await self.delete_material(req.material_name)
        if req.operation == "list_materials":
            return await self.list_materials(req.limit)
        raise ValueError(f"Unsupported material management operation: {req.operation}")

    async def _dispatch_material_slot(self, req: MaterialSlotRequestVO) -> ShadingMutationVO:
        if req.operation == "set_material":
            slot_idx = req.slot_index if req.slot_index is not None else 0
            return await self.set_material(req.object_name, req.material_name, slot_idx)
        if req.operation == "add_material_slot":
            return await self.add_material_slot(req.object_name, req.material_name or None)
        if req.operation == "assign_material_to_faces":
            return await self.assign_material_to_faces(
                req.object_name, req.material_name, req.face_indices, req.slot_index
            )
        raise ValueError(f"Unsupported material slot operation: {req.operation}")

    async def _dispatch_shader_graph(self, req: ShaderGraphRequestVO) -> ShadingOperationResult:
        if req.operation == "get_shader_graph":
            return await self.get_shader_graph(req.material_name, req.limit)
        if req.operation == "add_shader_node":
            if req.node_type is None:
                raise ValueError("node_type is required for add_shader_node")
            return await self.add_shader_node(req.material_name, req.node_type, req.node_name)
        if req.operation == "link_shader_nodes":
            if not all((req.from_node, req.from_socket, req.to_node, req.to_socket)):
                raise ValueError("from_node, from_socket, to_node, and to_socket are required")
            return await self.link_shader_nodes(
                req.material_name,
                req.from_node or "",
                req.from_socket or "",
                req.to_node or "",
                req.to_socket or "",
            )
        if req.operation == "remove_shader_node":
            if req.node_name is None:
                raise ValueError("node_name is required for remove_shader_node")
            return await self.remove_shader_node(req.material_name, req.node_name)
        raise ValueError(f"Unsupported shader graph operation: {req.operation}")

    async def _dispatch_surface_bsdf(self, req: SurfaceBsdfRequestVO) -> ShadingMutationVO:
        if req.operation == "configure_principled_bsdf":
            return await self.configure_principled_bsdf(
                req.material_name,
                base_color=req.base_color,
                metallic=req.metallic,
                roughness=req.roughness,
                ior=req.ior,
                transmission_weight=req.transmission_weight,
            )
        if req.operation == "set_emission_shader":
            return await self.set_emission_shader(
                req.material_name,
                emission_color=req.emission_color,
                emission_strength=req.emission_strength,
            )
        raise ValueError(f"Unsupported surface BSDF operation: {req.operation}")

    async def _dispatch_light_linking(self, req: LightLinkingRequestVO) -> ShadingMutationVO:
        if req.operation == "set_light_linking":
            if req.target_name is None:
                raise ValueError("target_name is required for set_light_linking")
            return await self.set_light_linking(
                req.light_name, req.target_name, role=req.role, link_state=req.link_state
            )
        if req.operation == "get_light_linking":
            return await self.get_light_linking(req.light_name)
        raise ValueError(f"Unsupported light linking operation: {req.operation}")

    def __repr__(self) -> str:
        return "ShadingOrchestrator()"
