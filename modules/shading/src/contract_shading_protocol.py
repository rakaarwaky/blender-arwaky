"""Shading domain contracts: protocol interfaces (ABCs).

Defines the 5 capability protocols for FR-Shading-001 through FR-Shading-005.
IShadingSlotProtocol supersedes the legacy ISetMaterialProtocol in modules/object.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from .taxonomy_shading_vo import (
    MaterialStateVO,
    ShaderGraphStateVO,
    ShadingMutationVO,
)


@runtime_checkable
class IShadingCodeExecutorProtocol(Protocol):
    """Structural contract for the Blender code execution port injected into shading executors.

    Implementations: CLI/MCP socket adapters (gateway) and the test FakeGateway.
    """

    async def execute_blender_code(self, code: str) -> object:
        """Execute a generated Blender Python code string and return its gateway response."""
        ...


class IShadingMaterialProtocol(ABC):
    """FR-Shading-001: Material data-block management."""

    @abstractmethod
    async def create_material(self, material_name: str) -> ShadingMutationVO:
        """Create a named Material data-block with use_nodes=True."""
        ...

    @abstractmethod
    async def duplicate_material(self, source_name: str, material_name: str) -> ShadingMutationVO:
        """Duplicate an existing Material data-block."""
        ...

    @abstractmethod
    async def delete_material(self, material_name: str) -> ShadingMutationVO:
        """Delete an existing Material data-block."""
        ...

    @abstractmethod
    async def list_materials(self, limit: int = 100) -> MaterialStateVO:
        """List Material data-blocks within bounded limit."""
        ...


class IShadingSlotProtocol(ABC):
    """FR-Shading-002: Object material slots and face-level material indices.

    Migrated from legacy modules/object ISetMaterialProtocol.
    """

    @abstractmethod
    async def set_material(
        self,
        object_name: str,
        material_name: str,
        slot_index: int = 0,
    ) -> ShadingMutationVO:
        """Assign an existing material to an object's material slot."""
        ...

    @abstractmethod
    async def add_material_slot(
        self,
        object_name: str,
        material_name: str | None = None,
    ) -> ShadingMutationVO:
        """Append a new material slot to a supported object."""
        ...

    @abstractmethod
    async def assign_material_to_faces(
        self,
        object_name: str,
        material_name: str,
        face_indices: tuple[int, ...],
        slot_index: int | None = None,
    ) -> ShadingMutationVO:
        """Assign a material to specific polygon face indices on a mesh object."""
        ...


class IShadingGraphProtocol(ABC):
    """FR-Shading-003: Shader node graph inspection and mutation."""

    @abstractmethod
    async def get_shader_graph(self, material_name: str, limit: int = 100) -> ShaderGraphStateVO:
        """Inspect nodes and links in a material's ShaderNodeTree."""
        ...

    @abstractmethod
    async def add_shader_node(
        self,
        material_name: str,
        node_type: str,
        node_name: str | None = None,
    ) -> ShadingMutationVO:
        """Add an allowlisted ShaderNode* to a material's node tree."""
        ...

    @abstractmethod
    async def link_shader_nodes(
        self,
        material_name: str,
        from_node: str,
        from_socket: str,
        to_node: str,
        to_socket: str,
    ) -> ShadingMutationVO:
        """Link two shader node sockets in a material's node tree."""
        ...

    @abstractmethod
    async def remove_shader_node(self, material_name: str, node_name: str) -> ShadingMutationVO:
        """Remove a node from a material's shader node tree."""
        ...


class IShadingSurfaceProtocol(ABC):
    """FR-Shading-004: Surface BSDF and emission shader configuration."""

    @abstractmethod
    async def configure_principled_bsdf(
        self,
        material_name: str,
        base_color: tuple[float, float, float, float] | None = None,
        metallic: float | None = None,
        roughness: float | None = None,
        ior: float | None = None,
        transmission_weight: float | None = None,
    ) -> ShadingMutationVO:
        """Configure bounded physical parameters on a material's Principled BSDF."""
        ...

    @abstractmethod
    async def set_emission_shader(
        self,
        material_name: str,
        emission_color: tuple[float, float, float, float] | None = None,
        emission_strength: float | None = None,
    ) -> ShadingMutationVO:
        """Configure emission color and strength on a material's surface/emission node."""
        ...


class IShadingLightLinkingProtocol(ABC):
    """FR-Shading-005: Per-object/collection receiver and blocker light linking."""

    @abstractmethod
    async def set_light_linking(
        self,
        light_name: str,
        target_name: str,
        role: str = "RECEIVER",
        link_state: str = "INCLUDE",
    ) -> ShadingMutationVO:
        """Add or update a receiver/blocker light-linking entry on a light object."""
        ...

    @abstractmethod
    async def get_light_linking(self, light_name: str) -> ShadingMutationVO:
        """Inspect receiver and blocker light-linking entries on a light object."""
        ...
