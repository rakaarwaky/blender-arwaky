"""Contract tests for modules/modeling taxonomy and protocol interfaces."""

from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from modules.modeling.src import (
    IModelingAggregate,
    IModelingCleanupProtocol,
    IModelingInspectionProtocol,
    IModelingMeshTransformProtocol,
    IModelingModifierProtocol,
    IModelingNormalsProtocol,
    IModelingObjectTransformProtocol,
    IModelingPrimitiveProtocol,
    IModelingTopologyProtocol,
    IModelingUvLayoutProtocol,
    IModelingVertexAttributeProtocol,
    ModelingCleanupExecutor,
    ModelingInspectionExecutor,
    ModelingNormalsExecutor,
    ModelingPrimitiveExecutor,
    ModelingTopologyExecutor,
)
from modules.modeling.src.taxonomy_modeling_constant import (
    ALLOWED_MODIFIER_TYPES,
    ALLOWED_PRIMITIVE_TYPES,
    EVENT_MESH_INSPECTED,
)
from modules.modeling.src.taxonomy_modeling_error import ModelingError, ModelingErrorCategory
from modules.modeling.src.taxonomy_modeling_event import ModelingOperationEvent
from modules.modeling.src.taxonomy_modeling_vo import (
    MeshInspectionRequestVO,
    MeshInspectionVO,
    ModelingCleanupVO,
    ModelingMutationVO,
)


def test_aggregate_inherits_all_ten_protocols() -> None:
    """IModelingAggregate must inherit all 10 FR protocols and declare execute()."""
    expected_bases = (
        IModelingInspectionProtocol,
        IModelingPrimitiveProtocol,
        IModelingTopologyProtocol,
        IModelingCleanupProtocol,
        IModelingNormalsProtocol,
        IModelingMeshTransformProtocol,
        IModelingObjectTransformProtocol,
        IModelingModifierProtocol,
        IModelingUvLayoutProtocol,
        IModelingVertexAttributeProtocol,
    )
    for base in expected_bases:
        assert issubclass(IModelingAggregate, base)
    assert "execute" in IModelingAggregate.__abstractmethods__


def test_part_a_executors_implement_expected_protocols() -> None:
    """Part A executors must implement their corresponding protocol ABCs."""
    assert issubclass(ModelingInspectionExecutor, IModelingInspectionProtocol)
    assert issubclass(ModelingPrimitiveExecutor, IModelingPrimitiveProtocol)
    assert issubclass(ModelingTopologyExecutor, IModelingTopologyProtocol)
    assert issubclass(ModelingCleanupExecutor, IModelingCleanupProtocol)
    assert issubclass(ModelingNormalsExecutor, IModelingNormalsProtocol)


def test_value_objects_are_frozen() -> None:
    """Taxonomy VOs, errors, and events must be immutable."""
    from typing import Any

    req = MeshInspectionRequestVO(object_name="Cube", limit=50)
    req_mut: Any = req
    with pytest.raises(FrozenInstanceError):
        req_mut.limit = 10

    resp = MeshInspectionVO(object_name="Cube", vertex_count=8, edge_count=12, polygon_count=6)
    resp_mut: Any = resp
    with pytest.raises(FrozenInstanceError):
        resp_mut.vertex_count = 10

    cleanup = ModelingCleanupVO(object_name="Cube", operation="merge_by_distance", changed=True, removed_vertices=2)
    assert cleanup.removed_vertices == 2

    mutation = ModelingMutationVO(object_name="Cube", operation="subdivide", changed=True)
    assert mutation.changed is True


def test_taxonomy_error_event_and_constants() -> None:
    """Taxonomy error rendering, event construction, and constants work as specified."""
    err = ModelingError(category=ModelingErrorCategory.VALIDATION, message="bad input")
    assert err.to_prompt() == "[validation] bad input"

    ev = ModelingOperationEvent(
        event_name=EVENT_MESH_INSPECTED,
        object_name="Cube",
        operation="get_statistics",
        changed=False,
        message="ok",
    )
    assert ev.event_name == "modeling.mesh.inspected"
    assert "CUBE" in ALLOWED_PRIMITIVE_TYPES
    assert "SUBSURF" in ALLOWED_MODIFIER_TYPES
