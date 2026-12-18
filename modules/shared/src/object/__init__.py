"""Object domain — taxonomy types and contracts.

Provides Value Objects, Entities, Events, Errors, Constants,
7 individual Protocol interfaces, and Aggregate facade.
"""

from . import (
    taxonomy_blender_object_entity,
    taxonomy_object_constant,
    taxonomy_object_error,
    taxonomy_object_event_vo,
    taxonomy_object_policy_vo,
    taxonomy_object_vo,
)
from .contract_apply_modifier_protocol import IApplyModifierProtocol
from .contract_create_primitive_protocol import ICreatePrimitiveProtocol
from .contract_delete_object_protocol import IDeleteObjectProtocol
from .contract_get_object_info_protocol import IGetObjectInfoProtocol
from .contract_object_operate_aggregate import IObjectOperateAggregate
from .contract_place_asset_protocol import IPlaceAssetProtocol
from .contract_set_material_protocol import ISetMaterialProtocol
from .contract_set_transform_protocol import ISetObjectTransformProtocol

__all__ = [
    "IApplyModifierProtocol",
    "ICreatePrimitiveProtocol",
    "IDeleteObjectProtocol",
    "IGetObjectInfoProtocol",
    "IObjectOperateAggregate",
    "IPlaceAssetProtocol",
    "ISetMaterialProtocol",
    "ISetObjectTransformProtocol",
    "taxonomy_blender_object_entity",
    "taxonomy_object_constant",
    "taxonomy_object_error",
    "taxonomy_object_event_vo",
    "taxonomy_object_policy_vo",
    "taxonomy_object_vo",
]
