"""Contract tests for modules/modeling taxonomy and protocol interfaces."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from typing import Any, get_args

import pytest

from modules.modeling.src import (
    IBlenderCodeExecutorProtocol,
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
    MeshCleanupRequestVO,
    MeshInspectionRequestVO,
    MeshInspectionVO,
    MeshNormalsRequestVO,
    MeshTransformRequestVO,
    ModelingCleanupVO,
    ModelingMutationVO,
    ModelingRequestVO,
    ModelingResponseVO,
    ModifierRequestVO,
    ObjectTransformRequestVO,
    PrimitiveCreationRequestVO,
    TopologyEditRequestVO,
    UvLayoutRequestVO,
    VertexAttributeRequestVO,
)
from modules.modeling.tests.conftest import FakeBlenderExecutor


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


def test_part_a_executors_implement_expected_protocols_and_instantiate() -> None:
    """Part A executors must implement their protocol ABCs and validate code_executor."""
    pairs = (
        (ModelingInspectionExecutor, IModelingInspectionProtocol),
        (ModelingPrimitiveExecutor, IModelingPrimitiveProtocol),
        (ModelingTopologyExecutor, IModelingTopologyProtocol),
        (ModelingCleanupExecutor, IModelingCleanupProtocol),
        (ModelingNormalsExecutor, IModelingNormalsProtocol),
    )
    fake = FakeBlenderExecutor()
    assert isinstance(fake, IBlenderCodeExecutorProtocol)
    for cls, protocol in pairs:
        assert issubclass(cls, protocol)
        instance = cls(fake)
        assert isinstance(instance, protocol)
        with pytest.raises(ValueError, match="code_executor"):
            cls(None)  # type: ignore[arg-type]


def test_value_objects_are_frozen() -> None:
    """Taxonomy VOs, errors, and events must be immutable."""
    req: Any = MeshInspectionRequestVO(object_name="Cube", limit=50)
    with pytest.raises(FrozenInstanceError):
        req.limit = 10

    prim_req: Any = PrimitiveCreationRequestVO(primitive_type="CUBE")
    with pytest.raises(FrozenInstanceError):
        prim_req.size = 5.0

    topo_req: Any = TopologyEditRequestVO(object_name="Cube", operation="subdivide")
    with pytest.raises(FrozenInstanceError):
        topo_req.cuts = 4

    cleanup_req: Any = MeshCleanupRequestVO(object_name="Cube", operation="fill_holes")
    with pytest.raises(FrozenInstanceError):
        cleanup_req.sides = 4

    normals_req: Any = MeshNormalsRequestVO(object_name="Cube", operation="set_shading")
    with pytest.raises(FrozenInstanceError):
        normals_req.smooth = False

    resp: Any = MeshInspectionVO(object_name="Cube", vertex_count=8, edge_count=12, polygon_count=6)
    for attr, val in (
        ("vertex_count", 10),
        ("triangle_count", 20),
        ("bounds_min", (1.0, 1.0, 1.0)),
        ("message", "changed"),
    ):
        with pytest.raises(FrozenInstanceError):
            setattr(resp, attr, val)

    cleanup: Any = ModelingCleanupVO(
        object_name="Cube", operation="merge_by_distance", changed=True, removed_vertices=2
    )
    assert cleanup.removed_vertices == 2
    with pytest.raises(FrozenInstanceError):
        cleanup.removed_vertices = 99

    mutation: Any = ModelingMutationVO(object_name="Cube", operation="subdivide", changed=True)
    assert mutation.changed is True
    with pytest.raises(FrozenInstanceError):
        mutation.message = "mutated"

    err: Any = ModelingError(category=ModelingErrorCategory.VALIDATION, message="bad")
    with pytest.raises(FrozenInstanceError):
        err.message = "mutated"

    ev: Any = ModelingOperationEvent(event_name=EVENT_MESH_INSPECTED, object_name="Cube")
    with pytest.raises(FrozenInstanceError):
        ev.changed = True


def test_modeling_request_and_response_unions_cover_expected_types() -> None:
    """ModelingRequestVO and ModelingResponseVO unions include all expected VO types."""
    req_types = set(get_args(ModelingRequestVO))
    assert req_types == {
        MeshInspectionRequestVO,
        PrimitiveCreationRequestVO,
        TopologyEditRequestVO,
        MeshCleanupRequestVO,
        MeshNormalsRequestVO,
        MeshTransformRequestVO,
        ObjectTransformRequestVO,
        ModifierRequestVO,
        UvLayoutRequestVO,
        VertexAttributeRequestVO,
    }
    resp_types = set(get_args(ModelingResponseVO))
    assert resp_types == {MeshInspectionVO, ModelingCleanupVO, ModelingMutationVO}


def test_taxonomy_error_event_and_constants() -> None:
    """Taxonomy error rendering, event construction, and constants work as specified."""
    err = ModelingError(category=ModelingErrorCategory.VALIDATION, message="bad input")
    assert err.event_context == ""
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
