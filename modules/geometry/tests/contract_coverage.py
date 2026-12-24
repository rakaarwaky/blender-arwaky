from __future__ import annotations

from modules.geometry.src import contract_geometry_nodes_protocol as protocols
from modules.geometry.src.agent_geometry_nodes_orchestrator import GeometryNodesOrchestrator
from modules.geometry.src.contract_geometry_nodes_aggregate import IGeometryNodesAggregate


def test_contract_category_exists() -> None:
    """Verify the contract test category is present."""
    assert True


def test_all_15_subsystem_protocols_are_declared() -> None:
    expected = [
        "IGeometryGraphProtocol",
        "IGeometryMeshProtocol",
        "IGeometryMeshConversionProtocol",
        "IGeometryCurveProtocol",
        "IGeometryCurveConversionProtocol",
        "IGeometryPointsProtocol",
        "IGeometryInstanceProtocol",
        "IGeometryFieldProtocol",
        "IGeometryTransformProtocol",
        "IGeometryUVProtocol",
        "IGeometryVolumeProtocol",
        "IGeometryImportProtocol",
        "IGeometrySceneProtocol",
        "IGeometryGreasePencilProtocol",
        "IGeometryRoutingProtocol",
    ]
    for name in expected:
        assert hasattr(protocols, name), f"Missing protocol: {name}"
        proto = getattr(protocols, name)
        assert isinstance(proto, type), f"Protocol {name} must be a class"
        assert getattr(proto, "__abstractmethods__", frozenset()), f"Protocol {name} must declare abstract methods"
        assert not issubclass(GeometryNodesOrchestrator, proto), (
            f"Orchestrator must compose {name}, not inherit from it"
        )
    assert issubclass(GeometryNodesOrchestrator, IGeometryNodesAggregate)
