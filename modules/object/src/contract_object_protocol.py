"""Object domain contract: protocol interfaces (ABCs).

Merged from:
- contract_apply_modifier_protocol (FR-OBJ-005: Manage Modifiers)
- contract_create_primitive_protocol (FR-OBJ-002: Create Primitive)
- contract_delete_object_protocol (FR-OBJ-006: Delete Object)
- contract_get_object_info_protocol (FR-OBJ-007: Get Object Info)
- contract_place_asset_protocol (FR-OBJ-001: Place Existing Object)
- contract_set_material_protocol (FR-OBJ-004: Set Material)
- contract_set_transform_protocol (FR-OBJ-003: Set Transform)

Capability implements these protocols. The Agent layer depends on them.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .taxonomy_object_vo import (
    ApplyModifierVO,
    CreatePrimitiveVO,
    DeleteObjectVO,
    GetObjectInfoVO,
    PlaceAssetVO,
    SetMaterialVO,
    SetObjectTransformVO,
)


class IApplyModifierProtocol(ABC):
    """Protocol interface for adding, updating, removing, or applying a modifier.

    FR-OBJ-005: Manage Modifiers
    """

    @abstractmethod
    async def apply_modifier(self, request: ApplyModifierVO) -> ApplyModifierVO:
        """Add, update, remove, or apply a modifier on an object."""
        ...


class ICreatePrimitiveProtocol(ABC):
    """Protocol interface for creating a basic geometric primitive.

    FR-OBJ-002: Create Primitive
    """

    @abstractmethod
    async def create_primitive(self, request: CreatePrimitiveVO) -> CreatePrimitiveVO:
        """Create a basic geometric or scene primitive."""
        ...


class IDeleteObjectProtocol(ABC):
    """Protocol interface for removing an object from the scene.

    FR-OBJ-006: Delete Object
    """

    @abstractmethod
    async def delete_object(self, request: DeleteObjectVO) -> DeleteObjectVO:
        """Remove an object from the scene."""
        ...


class IGetObjectInfoProtocol(ABC):
    """Protocol interface for retrieving detailed object information.

    FR-OBJ-007: Get Object Info
    """

    @abstractmethod
    async def get_object_info(self, request: GetObjectInfoVO) -> GetObjectInfoVO:
        """Retrieve detailed information about a specific object."""
        ...


class IPlaceAssetProtocol(ABC):
    """Protocol interface for placing an asset or existing object in the scene.

    FR-OBJ-001: Place Existing Object
    """

    @abstractmethod
    async def place_asset(self, request: PlaceAssetVO) -> PlaceAssetVO:
        """Position an existing object or imported asset at target transform."""
        ...


class ISetMaterialProtocol(ABC):
    """Protocol interface for assigning or creating a material on an object.

    FR-OBJ-004: Set Material
    Deprecated: Migrated to ``modules.shading.src.contract_shading_protocol.IShadingSlotProtocol``;
    retained in ``modules/object`` for legacy ``object`` key compatibility until PR 17.
    """

    @abstractmethod
    async def set_material(self, request: SetMaterialVO) -> SetMaterialVO:
        """Assign or create a material for an object."""
        ...


class ISetObjectTransformProtocol(ABC):
    """Protocol interface for modifying an object's transform.

    FR-OBJ-003: Set Transform
    """

    @abstractmethod
    async def set_object_transform(self, request: SetObjectTransformVO) -> SetObjectTransformVO:
        """Modify location, rotation, or scale of an existing object."""
        ...
