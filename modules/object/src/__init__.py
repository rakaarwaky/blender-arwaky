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
from .contract_object_operate_aggregate import IObjectOperateAggregate
from .contract_object_protocol import (
    IApplyModifierProtocol,
    ICreatePrimitiveProtocol,
    IDeleteObjectProtocol,
    IGetObjectInfoProtocol,
    IPlaceAssetProtocol,
    ISetMaterialProtocol,
    ISetObjectTransformProtocol,
)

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
